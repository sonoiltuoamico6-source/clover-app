import os
from fastapi import FastAPI, Request, HTTPException, Header, Form
from fastapi.responses import JSONResponse
import stripe
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional

import db
from slack_integration import send_slack_message
from outbound_engine import dispatch_autonomous_sequence
from forecasting_engine import calculate_telemetry_forecast
from rbac_vault import verify_rbac_permission, validate_admin_vault_token, audit_rbac_action
from enrichment_agent import run_autonomous_enrichment

load_dotenv()

app = FastAPI(title="Clover Enterprise Webhook Gateway")

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
ENDPOINT_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")  # Your Stripe signing secret (whsec_...)

@app.post("/webhook/stripe")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None)):
    """
    Listens to Stripe webhook events with strict signature verification
    and triggers internal database updates and Slack alerts.
    """
    payload = await request.body()
    
    # 1. Verify Stripe Signature if secret is provided
    if ENDPOINT_SECRET:
        try:
            event = stripe.Webhook.construct_event(
                payload, stripe_signature, ENDPOINT_SECRET
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid payload")
        except stripe.error.SignatureVerificationError:
            raise HTTPException(status_code=400, detail="Invalid signature")
    else:
        import json
        event = json.loads(payload)

    event_type = event.get("type")
    data_object = event.get("data", {}).get("object", {})

    try:
        # 2. Expanded Event Handlers
        if event_type == "invoice.payment_succeeded":
            invoice_number = data_object.get("number")
            customer_email = data_object.get("customer_email", "Unknown")
            
            if invoice_number:
                success = db.update_invoice_status_by_number(invoice_number, "PAID")
                if success:
                    db.log_event(task="STRIPE_WEBHOOK_SYNC", status="SUCCESS")
                    send_slack_message(f"💰 *Invoice Paid:* `INV-{invoice_number}` successfully paid by {customer_email}.")
                    return {"status": "success", "message": f"Invoice {invoice_number} marked as PAID."}

        elif event_type == "checkout.session.completed":
            session_id = data_object.get("id")
            customer_email = data_object.get("customer_details", {}).get("email", "Unknown")
            db.log_event(task="STRIPE_CHECKOUT_COMPLETED", status="SUCCESS")
            send_slack_message(f"🛒 *Checkout Completed:* Session `{session_id}` completed by {customer_email}.")
            return {"status": "success", "message": f"Checkout session {session_id} processed."}

        elif event_type == "customer.subscription.deleted":
            sub_id = data_object.get("id")
            db.log_event(task="STRIPE_SUBSCRIPTION_DELETED", status="WARNING")
            send_slack_message(f"⚠️ *Subscription Cancelled:* ID `{sub_id}` has been deleted.")
            return {"status": "success", "message": f"Subscription {sub_id} cancellation logged."}

        elif event_type == "invoice.payment_failed":
            invoice_number = data_object.get("number", "Unknown")
            db.log_event(task="STRIPE_PAYMENT_FAILED", status="ERROR")
            send_slack_message(f"❌ *Payment Failed:* Invoice `INV-{invoice_number}` payment attempt failed.")
            return {"status": "success", "message": f"Payment failure logged for {invoice_number}."}

        return {"status": "ignored", "event": event_type}

    except Exception as e:
        print(f"Webhook processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/webhook/lexoffice")
async def lexoffice_webhook(request: Request):
    """
    Listens to Lexoffice accounting webhooks for invoice status changes.
    """
    try:
        payload = await request.json()
        event_type = payload.get("eventType")
        
        if "INVOICE" in str(event_type).upper():
            invoice_number = payload.get("invoiceNumber", "INV-001")
            success = db.update_invoice_status_by_number(invoice_number, "PAID")
            if success:
                db.log_event(task="LEXOFFICE_WEBHOOK_SYNC", status="SUCCESS")
                send_slack_message(f"📄 *Lexoffice Synced:* Invoice `{invoice_number}` marked as PAID.")
                return {"status": "success", "message": f"Lexoffice invoice {invoice_number} synchronized."}
                
        return {"status": "received"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/create-checkout-session")
async def create_checkout_session(price_id: str = Form(...)):
    """
    Frontend endpoint to initiate a Stripe Checkout Session for your UI.
    """
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price": price_id,
                    "quantity": 1,
                },
            ],
            mode="subscription",
            success_url="https://unfailing-divisive-chapter.ngrok-free.dev/success?session_id={CHECKOUT_SESSION_ID}",
            cancel_url="https://unfailing-divisive-chapter.ngrok-free.dev/cancel",
        )
        return {"checkout_url": checkout_session.url}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- Feature 1: Multi-Channel Autonomous Outbound Sequencing Endpoint ---
class OutboundSequenceRequest(BaseModel):
    to_email: str
    subject: str
    body: str
    access_token: str
    refresh_token: str
    client_id: str
    client_secret: str

@app.post("/dispatch-sequence")
def trigger_outbound_sequence(payload: OutboundSequenceRequest):
    """
    Dispatches outbound sequencing with Supabase pre-flight ledger checks.
    """
    result = dispatch_autonomous_sequence(
        to_email=payload.to_email,
        subject=payload.subject,
        body=payload.body,
        access_token=payload.access_token,
        refresh_token=payload.refresh_token,
        client_id=payload.client_id,
        client_secret=payload.client_secret
    )
    return result

# --- Feature 2: Predictive Revenue Forecasting Endpoint ---
@app.get("/predictive-forecast")
def get_predictive_forecast():
    """
    API endpoint to retrieve telemetry-driven predictive revenue forecasts.
    """
    forecast_data = calculate_telemetry_forecast()
    return forecast_data

# --- Feature 3: Advanced RBAC & Security Vault Endpoint ---
class RBACSecurityRequest(BaseModel):
    user_email: str
    user_role: str
    required_tier: str
    action_name: str
    vault_token: Optional[str] = None

@app.post("/verify-security-vault")
def verify_security_vault(payload: RBACSecurityRequest):
    """
    Checks RBAC hierarchy permissions and cryptographic vault tokens before high-risk execution.
    """
    role_authorized = verify_rbac_permission(payload.user_role, payload.required_tier)
    
    if payload.required_tier == "Admin":
        vault_valid = validate_admin_vault_token(payload.vault_token) if payload.vault_token else False
        has_permission = role_authorized and vault_valid
    else:
        has_permission = role_authorized

    audit_rbac_action(payload.user_email, payload.user_role, payload.action_name, has_permission)

    if not has_permission:
        raise HTTPException(status_code=403, detail="Access Denied: Insufficient RBAC privileges or invalid Vault token.")

    return {
        "status": "AUTHORIZED",
        "message": f"Action '{payload.action_name}' successfully authorized for {payload.user_email}."
    }

# --- Feature 4: Autonomous Web-Scraping Enrichment Agent Endpoint ---
class EnrichmentRequest(BaseModel):
    company_name: str
    target_domain: str

@app.post("/enrich-company")
def enrich_company_agent(payload: EnrichmentRequest):
    """
    Triggers autonomous web scraping and signal extraction for lead enrichment.
    """
    result = run_autonomous_enrichment(
        company_name=payload.company_name,
        target_domain=payload.target_domain
    )
    return result