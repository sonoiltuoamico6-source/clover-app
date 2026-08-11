import streamlit as st
import requests

FASTAPI_URL = "http://localhost:8000"

def render_advanced_features_tab():
    st.subheader("⚡ Clover Advanced Enterprise Modules")
    st.markdown("Test and execute your newly deployed 100x bulletproof backend features.")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📧 Outbound Sequencing", 
        "📈 Predictive Forecast", 
        "🔒 RBAC Security Vault", 
        "🤖 Autonomous Enrichment"
    ])

    # --- Tab 1: Outbound Sequencing ---
    with tab1:
        st.markdown("### Multi-Channel Outbound Dispatch")
        st.info("Dispatches emails with automated Supabase pre-flight ledger checks.")
        
        to_email = st.text_input("Target Email", "client@acmeco.com")
        subject = st.text_input("Email Subject", "Scaling your enterprise ledger automation")
        body = st.text_area("Email Body", "Hi, noticed your recent growth. Let's talk about streamlining invoices.")
        
        access_token = st.text_input("Gmail Access Token", "mock_access_token", type="password")
        refresh_token = st.text_input("Gmail Refresh Token", "mock_refresh_token", type="password")
        client_id = st.text_input("Client ID", "mock_client_id")
        client_secret = st.text_input("Client Secret", "mock_client_secret", type="password")

        if st.button("Dispatch Outbound Sequence"):
            payload = {
                "to_email": to_email,
                "subject": subject,
                "body": body,
                "access_token": access_token,
                "refresh_token": refresh_token,
                "client_id": client_id,
                "client_secret": client_secret
            }
            try:
                res = requests.post(f"{FASTAPI_URL}/dispatch-sequence", json=payload)
                if res.status_code == 200:
                    st.json(res.json())
                else:
                    st.error(f"Error [{res.status_code}]: {res.json().get('detail', res.text)}")
            except requests.exceptions.ConnectionError:
                st.error("Connection Error: Could not reach the FastAPI backend. Make sure Uvicorn is running on port 8000.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

    # --- Tab 2: Predictive Revenue Forecasting ---
    with tab2:
        st.markdown("### Telemetry-Driven Revenue Forecasting")
        st.info("Analyzes immutable Supabase webhook logs and communication telemetry.")

        if st.button("Fetch Live Predictive Forecast"):
            try:
                res = requests.get(f"{FASTAPI_URL}/predictive-forecast")
                if res.status_code == 200:
                    st.json(res.json())
                else:
                    st.error(f"Error [{res.status_code}]: {res.json().get('detail', res.text)}")
            except requests.exceptions.ConnectionError:
                st.error("Connection Error: Could not reach the FastAPI backend. Make sure Uvicorn is running on port 8000.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

    # --- Tab 3: RBAC & Security Vault ---
    with tab3:
        st.markdown("### Context-Aware Security & Vault Validation")
        st.info("Enforces RBAC hierarchy and cryptographic master vault verification.")

        user_email = st.text_input("User Email", "admin@clover.ai")
        user_role = st.selectbox("User Role", ["Admin", "Manager", "Sales_Rep", "Support_Agent"])
        required_tier = st.selectbox("Required Tier", ["Admin", "Manager", "Sales_Rep", "Support_Agent"])
        action_name = st.text_input("Action Attempted", "mass_database_override")
        vault_token = st.text_input("Admin Vault Master Secret (if Admin)", type="password")

        if st.button("Verify Security Authorization"):
            payload = {
                "user_email": user_email,
                "user_role": user_role,
                "required_tier": required_tier,
                "action_name": action_name,
                "vault_token": vault_token if vault_token else None
            }
            try:
                res = requests.post(f"{FASTAPI_URL}/verify-security-vault", json=payload)
                if res.status_code == 200:
                    st.json(res.json())
                else:
                    st.error(f"Access Denied [{res.status_code}]: {res.json().get('detail', res.text)}")
            except requests.exceptions.ConnectionError:
                st.error("Connection Error: Could not reach the FastAPI backend. Make sure Uvicorn is running on port 8000.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

    # --- Tab 4: Autonomous Enrichment Agent ---
    with tab4:
        st.markdown("### Autonomous Web-Scraping Enrichment")
        st.info("Extracts operational pain points and generates an Opening Wedge mapped to Supabase.")

        company_name = st.text_input("Company Name", "Acme Logistics Corp")
        target_domain = st.text_input("Target Domain", "acmelogistics.com")

        if st.button("Run Autonomous Enrichment"):
            payload = {
                "company_name": company_name,
                "target_domain": target_domain
            }
            try:
                res = requests.post(f"{FASTAPI_URL}/enrich-company", json=payload)
                if res.status_code == 200:
                    st.json(res.json())
                else:
                    st.error(f"Error [{res.status_code}]: {res.json().get('detail', res.text)}")
            except requests.exceptions.ConnectionError:
                st.error("Connection Error: Could not reach the FastAPI backend. Make sure Uvicorn is running on port 8000.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")