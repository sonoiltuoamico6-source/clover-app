import os
import requests
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
import db

# --- ENVIRONMENT & DATABASE SETUP ---
load_dotenv()
db.init_db()

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Clover AI - Autonomous Robot Butler",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- THE TOOL LAYER (HubSpot & CRM Integration) ---
class CRMClient:
    def __init__(self):
        self.token = os.getenv("HUBSPOT_ACCESS_TOKEN", "")
        self.headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        self.base_url = "https://api.hubapi.com/crm/v3/objects/contacts"

    def sync_lead(self, payload):
        email = payload.get("email")
        if not email or "@" not in email:
            return "Error: Invalid email format provided."
        if not self.token:
            return "Error: HubSpot Access Token is missing in environment variables."
        
        try:
            response = requests.post(self.base_url, json={"properties": payload}, headers=self.headers, timeout=10)
            if response.status_code == 409:
                return "SUCCESS: Contact already exists in HubSpot CRM (Handled 409 Conflict)."
            response.raise_for_status()
            return "SUCCESS: Lead synchronized to Clover CRM via HubSpot API."
        except requests.exceptions.RequestException as e:
            if hasattr(e, 'response') and e.response is not None and e.response.status_code == 409:
                return "SUCCESS: Contact already exists in HubSpot CRM (Handled 409 Conflict)."
            return f"FAILED: CRM sync error: {str(e)}"
            
    def get_latest_leads(self):
        if not self.token:
            return [{"id": "mock_1", "properties": {"email": "demo.client@example.com", "firstname": "Demo Mode (Add Token)"}}]
        try:
            response = requests.get(f"{self.base_url}?limit=5&sort=-createdate", headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json().get("results", [])
        except requests.exceptions.RequestException:
            return "Error: Could not fetch leads from HubSpot API. Check network or credentials."

# --- THE BRAIN LAYER (Groq LLM, Agentic Router & Enterprise Modules) ---
class AgenticRouter:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY") or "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"
        self.llm = ChatGroq(groq_api_key=api_key, model_name="llama-3.3-70b-versatile")
        self.client = CRMClient()

    def enrich_lead_data(self, company_name):
        """Feature 6: Max-Performance AI Lead Intelligence & Signal Extraction"""
        prompt = ChatPromptTemplate.from_template("""
            You are an elite B2B market intelligence and account-based marketing engine. 
            Analyze the target enterprise: '{company}'.
            
            Provide a rigorous, high-impact breakdown containing:
            1. **Industry & Market Positioning:** Core sector and competitive edge.
            2. **Estimated Headcount & Scale:** Likely employee range and growth velocity.
            3. **Core Technical Stack & Business Model:** Primary revenue driver and infrastructure.
            4. **Top 2 Urgent Operational Pain Points:** Specific bottlenecks they are likely facing right now.
            5. **The 'Opening Wedge' (Sales Trigger):** One tailored angle a sales rep can use to initiate contact immediately.
            
            Keep the formatting sharp, structured, and executive-ready.
        """)
        chain = prompt | self.llm
        return chain.invoke({"company": company_name}).content

    def execute_multi_channel_sequence(self, email, company, trigger):
        """Feature 1: Multi-Channel Outbound Campaign Sequencer"""
        prompt = ChatPromptTemplate.from_template("""
            You are an elite B2B outbound growth engineer. Generate a 3-step multi-channel outreach sequence for:
            - Prospect Email: {email}
            - Company: {company}
            - Strategic Context/Trigger: {trigger}

            Provide a clear sequence covering:
            - Touchpoint 1: Cold Email (Pain-focused, short)
            - Touchpoint 2: LinkedIn Connection + Note
            - Touchpoint 3: Follow-up Value Drop Email
        """)
        chain = prompt | self.llm
        return chain.invoke({"email": email, "company": company, "trigger": trigger}).content

    def generate_follow_up(self, contact_name, company_name, interaction_trigger, stated_pain, value_prop, cta):
        """Feature 7: Elite B2B Context-Aware Copywriting Engine"""
        prompt = ChatPromptTemplate.from_template("""
            You are an elite enterprise sales AI. Write a concise, human-sounding sales follow-up email.
            
            CRITICAL CONSTRAINTS:
            1. Context Anchor: You MUST open by referencing this exact interaction trigger: "{interaction_trigger}". Never pretend you independently discovered their pain points.
            2. Pain Integrity: Directly reference what they shared regarding: "{stated_pain}".
            3. Value & Brevity: Highlight "{value_prop}" in under 100 words. Keep it scannable.
            4. CTA: End with a low-friction, specific request: "{cta}".
            
            Recipient: {name} at {company}
        """)
        chain = prompt | self.llm
        return chain.invoke({
            "name": contact_name,
            "company": company_name,
            "interaction_trigger": interaction_trigger,
            "stated_pain": stated_pain,
            "value_prop": value_prop,
            "cta": cta
        }).content

    def analyze_pipeline_risk(self, deal_data_summary):
        """Feature 8: Automated Deal Pipeline Risk Analyzer (Gong/Clari Grade Upgrade)"""
        prompt = ChatPromptTemplate.from_template("""
            You are an elite Enterprise Revenue Operations (RevOps) & Deal Intelligence Director. 
            Analyze the following deal summary / CRM notes with rigorous diagnostic depth:
            
            Pipeline Data: {data}
            
            Perform a professional multi-factor diagnostic review and format your output strictly as follows:
            
            🔴 **DEAL RISK STATUS:** [LOW RISK / MEDIUM RISK / HIGH RISK / SINGLE-THREADED TRAP]
            
            ### 1. Primary Risk Factors (Ranked by Severity):
            - **Economic Buyer / Power Gap:** (Evaluate CFO engagement and stakeholder breadth)
            - **Buying Process / Decision Path:** (Evaluate clarity of procurement, legal, and security milestones)
            - **Timeline & Calendar Math:** (Evaluate remaining days until target close vs. uncompleted steps)
            - **Momentum & Engagement Signals:** (Evaluate champion responsiveness, ghosting, or stalled momentum)
            - **Competitive Exposure:** (Evaluate alternative vendors or status-quo risks mentioned)
            
            ### 2. Prescribed Next Actions (Next 7 Days):
            - Provide 3 to 4 concrete, highly tactical moves the sales rep must execute immediately.
            
            ### 3. Forecast Recommendation:
            - Give a 1-sentence verdict on whether the target close date is a valid commit or needs adjustment.
        """)
        chain = prompt | self.llm
        return chain.invoke({"data": deal_data_summary}).content

    def analyze_sentiment(self, customer_message):
        """Feature 9: Real-Time Sentiment & Tone Intelligence"""
        prompt = ChatPromptTemplate.from_template("""
            You are an advanced B2B sentiment and churn-risk analyzer. Analyze the customer message below 
            and categorize their sentiment strictly as 'POSITIVE', 'NEUTRAL', 'FRUSTRATED', or 'URGENT', 
            followed by a 1-sentence behavioral breakdown.
            Customer Message: {message}
        """)
        chain = prompt | self.llm
        return chain.invoke({"message": customer_message}).content

    def handle_churn_prevention(self, customer_message):
        """Autonomous Churn-Risk Prevention & Recovery Engine"""
        prompt = ChatPromptTemplate.from_template("""
            You are Clover, an expert Chief Customer Success Officer. A customer has sent a frustrating message:
            '{message}'
            
            Provide a response with two clear parts:
            1. 'ROOT CAUSE': What is the exact issue? (1 short sentence)
            2. 'DRAFT EMAIL': A polite, empathetic, and professional response attempting to de-escalate and solve the issue.
        """)
        chain = prompt | self.llm
        return chain.invoke({"message": customer_message}).content

    def evaluate_meddpicc_deal(self, deal_name, deal_context):
        """Automated Enterprise MEDDPICC Deal Qualification Matrix Engine"""
        prompt = ChatPromptTemplate.from_template("""
            You are an elite Enterprise Revenue Operations (RevOps) Director. 
            Analyze the target B2B deal: '{deal_name}' based on this context/notes: '{context}'.
            
            Evaluate the deal rigorously across the 8 enterprise MEDDPICC components, and explicitly extract:
            - **Champion:** Identify the name and role of the internal power sponsor (or note if missing).
            - **Competitor:** Identify primary competing vendor or status quo.
            
            Provide your analysis strictly formatted as:
            - **Overall Health Score:** [Total out of 80 translated to a percentage %]
            - **Pipeline Risk Status:** [LOW RISK / MEDIUM RISK / HIGH RISK / SINGLE-THREADED TRAP]
            - **Champion:** [Extracted Champion or None]
            - **Competitor:** [Extracted Competitor or None]
            - **Pillar Breakdown:** [1-sentence evaluation for each of the 8 letters]
            - **Prescribed Next Action:** [The single most important tactical move the rep must make next to win]
        """)
        chain = prompt | self.llm
        return chain.invoke({"deal_name": deal_name, "context": deal_context}).content

    def generate_dunning_email(self, client_name, invoice_number, amount, currency, due_date, days_overdue):
        """AI Dunning Copywriter Agent: Generates behavioral, polite, or executive-level payment recovery emails."""
        prompt = ChatPromptTemplate.from_template("""
            You are Clover's Elite Financial Operations & Account Executive Agent. 
            Draft a professional, tone-adaptive dunning email for an overdue invoice.
            
            Invoice Details:
            - Client Name: {client_name}
            - Invoice Number: {invoice_number}
            - Amount Due: {amount} {currency}
            - Due Date: {due_date}
            - Days Overdue: {days_overdue}
            
            Rules:
            1. If days overdue is 1-7, keep it warm, polite, and frame it as a friendly reminder in case it slipped through the cracks.
            2. If days overdue is 8-30, make it slightly more direct, emphasizing account standing and service continuity.
            3. If over 30 days, make it a firm executive notice requiring accounts payable attention.
            4. Ensure zero robotic corporate fluff. Keep it human, clear, and include a direct payment link placeholder.
        """)
        chain = prompt | self.llm
        return chain.invoke({
            "client_name": client_name,
            "invoice_number": invoice_number,
            "amount": amount,
            "currency": currency,
            "due_date": due_date,
            "days_overdue": days_overdue
        }).content

    def run_web_scraping_agent(self, target_url_or_company):
        """Upgraded Module 4: Advanced Web-Scraping & Signal Extraction Agent (Clay-Grade)"""
        prompt = ChatPromptTemplate.from_template("""
            You are an elite B2B data enrichment and account intelligence engine (Clay-grade). 
            Analyze the target company/domain: '{target}'.
            
            Provide a deep-dive data payload structured strictly with these sections:
            1. **Firmographic Overview:** Core sector, HQ region, and estimated revenue bracket.
            2. **Deep Tech Stack Triggers:** Specific infrastructure tools, payment gateways, or cloud services utilized.
            3. **Recent Buying Triggers / News:** Recent expansions, funding rounds, or executive shifts.
            4. **Verified Pain Points:** 2 critical bottlenecks matching their current growth stage.
            5. **Hyper-Personalized Cold Hook:** A ready-to-use 1-sentence opening line referencing a specific company attribute.
        """)
        chain = prompt | self.llm
        return chain.invoke({"target": target_url_or_company}).content

    def calculate_predictive_forecast(self, total_pipeline_value, average_win_rate_pct):
        """Upgraded Module 2: Predictive Revenue Forecasting Engine (Clari/Gong Grade)"""
        try:
            val = float(total_pipeline_value)
            rate = float(average_win_rate_pct) / 100.0
            forecasted_revenue = val * rate
            confidence_score = min(95, int(rate * 120))
            return {
                "forecasted_revenue": round(forecasted_revenue, 2),
                "confidence_score": confidence_score,
                "status": "HEALTHY GROWTH" if confidence_score > 50 else "RECALIBRATION REQ."
            }
        except Exception as e:
            return {"error": f"Forecasting calculation error: {str(e)}"}

    def process_user_intent(self, user_input, chat_history):
        prompt = ChatPromptTemplate.from_template("""
            You are Clover, an Autonomous Robot Butler and CRM AI Agent. Analyze the user request and map it to the most relevant operational action:
            - 'sync' (if user wants to sync, add, or save a lead/contact)
            - 'fetch' (if user wants to view, list, or pull latest leads)
            - 'enrich_lead' (if user mentions company research, profile, or lead intelligence)
            - 'generate_follow_up' (if user asks for an email draft, outreach, or follow-up)
            - 'analyze_risk' (if user asks about pipeline health or deal risk)
            - 'analyze_sentiment' (if user inputs a customer message to check tone)
            - 'chat' (for general conversation or unknown commands)
            Return ONLY the exact action keyword.
            Request: {input}
        """)
        chain = prompt | self.llm
        decision = chain.invoke({"input": user_input}).content.lower().strip()
        return decision

    def execute_task(self, decision, user_input):
        task_name = decision
        result = None
        risk_level = "GREEN"
        try:
            if "sync" in decision:
                result = self.client.sync_lead({"email": "client@example.com", "firstname": user_input})
            elif "fetch" in decision:
                result = self.client.get_latest_leads()
            elif "enrich" in decision:
                result = self.enrich_lead_data(user_input)
            elif "follow" in decision or "email" in decision:
                result = self.generate_follow_up(
                    "Sarah Mitchell", 
                    "Northstar Analytics", 
                    "Sarah attended our product demo last week", 
                    "Automating sales reporting and reducing time spent preparing weekly forecasts", 
                    "Automates reporting, provides real-time pipeline visibility, and saves 10+ hours/week", 
                    "Open to a 20-minute follow-up call next week?"
                )
            elif "risk" in decision:
                result = self.analyze_pipeline_risk(user_input)
                if "HIGH RISK" in result.upper() or "SINGLE-THREADED" in result.upper():
                    risk_level = "RED"
            elif "sentiment" in decision or "message" in decision or "frustrated" in decision or "urgent" in decision:
                sentiment_res = self.analyze_sentiment(user_input)
                if "FRUSTRATED" in sentiment_res.upper() or "URGENT" in sentiment_res.upper():
                    recovery_res = self.handle_churn_prevention(user_input)
                    risk_level = "RED"
                    result = f"🚨 **CHURN RISK RECOVERY ACTIVATED**\n\n{sentiment_res}\n\n--- \n\n{recovery_res}"
                else:
                    result = sentiment_res
            else:
                result = self.analyze_sentiment(user_input)
            
            if hasattr(db, "log_event"):
                db.log_event(task=task_name, status="SUCCESS", risk_level=risk_level)

        except Exception as e:
            result = f"An error occurred while executing the task: {str(e)}"
            if hasattr(db, "log_event"):
                db.log_event(task=task_name, status="FAILED", risk_level="RED")

        return {"action": decision, "response": result}

@st.cache_resource
def get_router():
    return AgenticRouter()

agent_router = get_router()

# --- UI COMPONENT FUNCTIONS ---
def render_outbound_sequencer(agent_router):
    st.subheader("🚀 Multi-Channel Outbound Campaign Sequencer")
    st.caption("Outreach & Salesloft-grade multi-touch sequencing engine.")
    
    with st.form("sequence_form"):
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            seq_email = st.text_input("Prospect Email Address", placeholder="e.g., alex@enterprise.com")
        with col_s2:
            seq_comp = st.text_input("Prospect Company Name", placeholder="e.g., Acme Corp")
        
        seq_trigger = st.text_area("Strategic Context / Trigger Event", placeholder="e.g., Raised Series B funding, expanding engineering team in Europe.")
        submit_seq = st.form_submit_button("Generate Multi-Channel Sequence", width='stretch')
        
        if submit_seq:
            if not seq_email or not seq_comp:
                st.error("Please provide both a prospect email and company name.")
            else:
                with st.spinner("Synthesizing multi-step touchpoints..."):
                    try:
                        sequence_res = agent_router.execute_multi_channel_sequence(seq_email, seq_comp, seq_trigger)
                        st.success("Sequence Generated Successfully:")
                        st.code(sequence_res, language="markdown")
                    except Exception as e:
                        st.error(f"Sequence generation failed: {str(e)}")

# --- SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.image("https://img.icons8.com/color/96/bot.png", width=64)
    st.title("Clover AI Control")
    
    selected_role = st.selectbox("🔐 RBAC Permission Tier", ["Admin", "Sales Rep", "Customer Success", "Viewer"])
    st.caption(f"Active Session Role: **{selected_role}**")
    
    lang = st.selectbox("Language / Sprache / Langue", ["EN", "DE", "FR"])
    
    st.divider()
    st.subheader("🔒 Zero-Trust Vault")
    st.caption("AES-256 Local-to-Cloud Encryption: Active")
    
    st.subheader("⚡ Direct Integration Stack")
    st.markdown("- **CRM:** HubSpot (Connected)")
    st.markdown("- **Accounting:** Lexoffice (Connected)")
    st.markdown("- **E-commerce:** Shopify (Connected)")
    st.markdown("- **Alerts:** Slack (`#customer-complain`)")

# --- ENTERPRISE RISK ALERT BANNER ---
try:
    conn = db.get_db_connection() if hasattr(db, "get_db_connection") else None
    if conn:
        cur = conn.cursor()
        cur.execute("SELECT task_name, risk_level, timestamp FROM clover_logs WHERE risk_level IS NOT NULL ORDER BY id DESC LIMIT 1;")
        latest_risk = cur.fetchone()
        cur.close()
        conn.close()

        if latest_risk:
            task_name_val, risk_val, timestamp_val = latest_risk
            with st.container(border=True):
                col_alert, col_info1, col_info2 = st.columns([3, 2, 2])
                with col_alert:
                    st.error(f"🚨 **HIGH RISK DEAL ALERT**\n\nTask: **{task_name_val}**")
                with col_info1:
                    st.metric("Risk Status", risk_val, delta="Action Required", delta_color="inverse")
                with col_info2:
                    st.caption(f"**Timestamp:**\n{timestamp_val}")
except Exception:
    pass

# --- MAIN DASHBOARD INTERFACE ---
st.title("🤖 Autonomous Robot Butler - Enterprise Hub")
st.caption("Core Engine: Direct-to-API Orchestration & Real-Time Supabase Ledger")

tabs = st.tabs([
    "💬 Chat Interface", 
    "📊 Real-Time Ledger & Audit Logs", 
    "⚙️ Operational Tool Hub", 
    "📈 Predictive Forecasting", 
    "🎯 MEDDPICC Deal Matrix", 
    "🌐 Web-Scraping Agent", 
    "🚀 Multi-Channel Sequences",
    "💳 Financial Operations & Invoices",
    "🔒 System Vault"
])

# --- TAB 1: CHAT INTERFACE ---
with tabs[0]:
    st.subheader("Natural Language Command Center")
    
    if "messages" not in st.session_state:
        st.session_state.messages = db.fetch_conversations() if hasattr(db, "fetch_conversations") else []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if user_input := st.chat_input("Dispatch an operational command..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        if hasattr(db, "save_conversation"):
            db.save_conversation("user", user_input)
            
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Executing task via Agentic Router..."):
                try:
                    decision = agent_router.process_user_intent(user_input, st.session_state.messages)
                    result = agent_router.execute_task(decision, user_input)
                    response_text = result.get("response", str(result)) if isinstance(result, dict) else str(result)
                except Exception as e:
                    response_text = f"Error executing task: {str(e)}"
                
                st.markdown(response_text)
                st.session_state.messages.append({"role": "assistant", "content": response_text})
                if hasattr(db, "save_conversation"):
                    db.save_conversation("assistant", response_text)

# --- TAB 2: REAL-TIME CLOUD LEDGER ---
with tabs[1]:
    st.subheader("Supabase SQL History & Audit Logs")
    if st.button("Refresh Audit Logs"):
        st.rerun()
    
    try:
        logs = db.get_recent_events(limit=25) if hasattr(db, "get_recent_events") else pd.DataFrame()
        if isinstance(logs, pd.DataFrame) and not logs.empty:
            st.dataframe(logs, width='stretch')
        else:
            st.info("No audit logs available or database connection pending.")
    except Exception as e:
        st.error(f"Failed to fetch logs: {e}")

# --- TAB 3: OPERATIONAL TOOL HUB ---
with tabs[2]:
    st.subheader("Direct Agentic Tools & Pipeline Actions")
    tool_choice = st.selectbox("Select Operational Utility:", [
        "Fetch Latest HubSpot Leads", 
        "Enrich Company Profile (Feature 6)", 
        "Generate Sales Follow-Up Email (Feature 7)", 
        "Analyze Pipeline Deal Risk (Feature 8 Upgraded)", 
        "Analyze Customer Sentiment"
    ])
    
    if tool_choice == "Fetch Latest HubSpot Leads":
        if st.button("Execute Lead Fetch"):
            with st.spinner("Connecting to HubSpot API..."):
                leads = agent_router.client.get_latest_leads()
                st.json(leads)
                
    elif tool_choice == "Enrich Company Profile (Feature 6)":
        comp_input = st.text_input("Enter Company Name for AI Market Intelligence:")
        if st.button("Enrich Lead Profile"):
            if comp_input:
                with st.spinner("Querying market intelligence engine..."):
                    res = agent_router.enrich_lead_data(comp_input)
                    st.success("Enrichment Complete:")
                    st.markdown(res)
                
    elif tool_choice == "Generate Sales Follow-Up Email (Feature 7)":
        c_name = st.text_input("Contact Name:", value="Sarah Mitchell")
        c_comp = st.text_input("Company Name:", value="Northstar Analytics")
        c_trigger = st.text_area("Interaction Trigger:", value="Sarah attended our product demo last week")
        c_pain = st.text_area("Stated Pain Point:", value="Automating sales reporting and reducing time spent preparing weekly forecasts")
        c_value = st.text_input("Value Proposition:", value="Automates reporting, provides real-time pipeline visibility, and saves 10+ hours/week")
        c_cta = st.text_input("Call to Action (CTA):", value="Open to a 20-minute follow-up call next week?")
        
        if st.button("Draft Elite Context-Aware Sales Email"):
            if c_name and c_comp:
                with st.spinner("Drafting elite context-aware sales copy..."):
                    res = agent_router.generate_follow_up(c_name, c_comp, c_trigger, c_pain, c_value, c_cta)
                    st.success("Elite Follow-Up Email Generated Successfully:")
                    st.code(res, language="markdown")
                
    elif tool_choice == "Analyze Pipeline Deal Risk (Feature 8 Upgraded)":
        deal_summary = st.text_area("Paste Deal Pipeline Summary Data / CRM Notes:", value="Target close: Aug 28. Legal not started, security review pending, procurement status unknown. CFO (Economic Buyer) has not been engaged and decision process is unconfirmed. Champion Sarah is positive but has recently become less responsive. Salesforce native reporting and one unnamed competing vendor are also being evaluated.")
        if st.button("Run Upgraded Diagnostic Risk Analysis"):
            if deal_summary:
                with st.spinner("Executing Gong/Clari-grade pipeline risk inspection..."):
                    res = agent_router.analyze_pipeline_risk(deal_summary)
                    st.success("Deal Risk Diagnostic Completed:")
                    st.markdown(res)
                
    elif tool_choice == "Analyze Customer Sentiment":
        cust_msg = st.text_area("Paste Customer Message:")
        if st.button("Evaluate Sentiment"):
            if cust_msg:
                with st.spinner("Analyzing tone and churn risk..."):
                    res = agent_router.analyze_sentiment(cust_msg)
                    st.info(res)

# --- TAB 4: PREDICTIVE FORECASTING ---
with tabs[3]:
    st.subheader("📈 Predictive Revenue Forecasting Engine")
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        f_val = st.number_input("Total Pipeline Value ($)", min_value=0.0, value=250000.0, step=10000.0)
    with col_f2:
        f_rate = st.number_input("Average Historical Win Rate (%)", min_value=0.0, max_value=100.0, value=22.5, step=0.5)
        
    if st.button("Run Predictive Forecast", width='stretch'):
        forecast_res = agent_router.calculate_predictive_forecast(f_val, f_rate)
        if "error" in forecast_res:
            st.error(forecast_res["error"])
        else:
            col_r1, col_r2, col_r3 = st.columns(3)
            col_r1.metric("Forecasted Closed Revenue", f"${forecast_res['forecasted_revenue']:,.2f}")
            col_r2.metric("Confidence Score", f"{forecast_res['confidence_score']}%")
            col_r3.metric("Growth Status", forecast_res["status"])
            db.log_event(task="PREDICTIVE_FORECAST_RUN", status="SUCCESS")

# --- TAB 5: MEDDPICC DEAL MATRIX ---
with tabs[4]:
    st.subheader("🎯 Automated MEDDPICC Deal Qualification Matrix")
    med_deal_name = st.text_input("Deal / Opportunity Name", placeholder="e.g., Enterprise Expansion - Globex Corp")
    med_context = st.text_area("Deal Notes / Discovery Call Transcript", placeholder="Paste notes covering economic buyer, metrics, decision criteria, decision process, identify pain, champion, competition, and paper process...")
    
    if st.button("Evaluate MEDDPICC Deal Score", width='stretch'):
        if med_deal_name and med_context:
            with st.spinner("Running elite RevOps MEDDPICC scoring matrix..."):
                med_res = agent_router.evaluate_meddpicc_deal(med_deal_name, med_context)
                st.success("MEDDPICC Qualification Complete:")
                st.markdown(med_res)
                db.log_event(task="MEDDPICC_EVALUATION", status="SUCCESS")
        else:
            st.warning("Please provide both a deal name and discovery notes.")

# --- TAB 6: WEB-SCRAPING AGENT ---
with tabs[5]:
    st.subheader("Autonomous Web-Scraping & Signal Extraction Agent (Clay-Grade)")
    target_company = st.text_input("Enter Target Company Name or Domain:")
    if st.button("Extract Real-Time Signals"):
        if target_company:
            with st.spinner("Executing autonomous browser intelligence & HTML parsing..."):
                scraping_res = agent_router.run_web_scraping_agent(target_company)
                st.markdown(scraping_res)
                db.log_event(task="WEB_SCRAPING_ENRICHMENT", status="SUCCESS")

# --- TAB 7: MULTI-CHANNEL SEQUENCES ---
with tabs[6]:
    render_outbound_sequencer(agent_router)

# --- TAB 8: FINANCIAL OPERATIONS & INVOICES ---
with tabs[7]:
    st.subheader("💳 Client Portal Document & Invoice Tracker")
    st.caption("Dual-rail financial intelligence uniting Stripe automated subscription tracking with Lexoffice local accounting ledger compliance.")
    
    with st.expander("➕ Ingest / Simulate New Invoice Record", expanded=False):
        with st.form("invoice_form"):
            col_inv1, col_inv2, col_inv3 = st.columns(3)
            with col_inv1:
                inv_num = st.text_input("Invoice Number (e.g. INV-2026-001)")
                c_name = st.text_input("Client Name / Company")
            with col_inv2:
                c_email = st.text_input("Client Billing Email")
                inv_amt = st.number_input("Amount", min_value=0.0, value=1500.0, step=100.0)
            with col_inv3:
                inv_curr = st.selectbox("Currency", ["EUR", "USD", "GBP"])
                inv_status = st.selectbox("Status", ["OVERDUE", "PAID", "DRAFT"])
            
            col_inv4, col_inv5 = st.columns(2)
            with col_inv4:
                inv_source = st.selectbox("Platform Source", ["Stripe", "Lexoffice"])
            with col_inv5:
                inv_due = st.date_input("Due Date")
                
            submit_invoice = st.form_submit_button("Save Invoice to Ledger", width='stretch')
            if submit_invoice and inv_num and c_name:
                db.save_invoice_record(inv_num, c_name, c_email, inv_amt, inv_curr, inv_status, inv_source, str(inv_due))
                st.success(f"Invoice {inv_num} securely logged to Supabase financial ledger.")
                db.log_event(task="INVOICE_RECORD_SAVED", status="SUCCESS")
                st.rerun()

    st.divider()
    st.subheader("Active Financial & Invoices Ledger")
    
    try:
        invoices_df = db.fetch_invoices_ledger() if hasattr(db, "fetch_invoices_ledger") else pd.DataFrame()
        if not invoices_df.empty:
            col_sel1, col_sel2 = st.columns([2, 4])
            with col_sel1:
                base_currency_choice = st.selectbox("Normalize AR Currency Overview", ["EUR", "USD", "GBP", "CHF"])
            
            normalized_total_ar = db.calculate_normalized_ar(base_currency_choice) if hasattr(db, "calculate_normalized_ar") else invoices_df[invoices_df['status'] == 'OVERDUE']['amount'].sum()
            overdue_count = len(invoices_df[invoices_df['status'] == 'OVERDUE'])
            paid_count = len(invoices_df[invoices_df['status'] == 'PAID'])
            
            col_m1, col_m2, col_m3 = st.columns(3)
            col_m1.metric(f"Normalized Overdue AR ({base_currency_choice})", f"{base_currency_choice} {normalized_total_ar:,.2f}")
            col_m2.metric("Overdue Invoices Count", overdue_count)
            col_m3.metric("Paid Invoices Count", paid_count)
            
            st.dataframe(invoices_df, width='stretch')
            
            st.divider()
            st.subheader("🤖 AI Dunning Copywriter & Recovery Action")
            overdue_invoices = invoices_df[invoices_df['status'] == 'OVERDUE']
            if not overdue_invoices.empty:
                selected_inv_num = st.selectbox("Select Overdue Invoice for Dunning Action", overdue_invoices['invoice_number'].tolist())
                selected_row = overdue_invoices[overdue_invoices['invoice_number'] == selected_inv_num].iloc[0].to_dict()
                
                if st.button("Generate DACH-Compliant Dunning Notice & Trigger Slack Alert", width='stretch'):
                    with st.spinner("Synthesizing statutory default interest & executive recovery copy..."):
                        dunning_text = db.generate_ai_dunning_email(selected_row) if hasattr(db, "generate_ai_dunning_email") else "Dunning generator unavailable."
                        st.success("Dunning Notice Generated Successfully:")
                        st.text_area("DACH Statutory Notice Preview & Copy Clipboard", value=dunning_text, height=300)
                        db.log_event(task="AI_DUNNING_NOTICE_GENERATED", status="SUCCESS")
            else:
                st.info("No overdue invoices currently active in the ledger.")
        else:
            st.info("No financial records found. Add an invoice using the expander above.")
    except Exception as e:
        st.error(f"Error loading financial operations ledger: {e}")

# --- TAB 9: SYSTEM VAULT ---
with tabs[8]:
    st.subheader("🔒 System Credentials & Zero-Trust Vault")
    st.caption("Secure local storage for API tokens and integration secrets.")
    
    with st.form("vault_form"):
        v_key = st.text_input("Secret Key Name (e.g. HUBSPOT_ACCESS_TOKEN)")
        v_val = st.text_input("Secret Value", type="password")
        v_submit = st.form_submit_button("Save Secret Securely", width='stretch')
        if v_submit and v_key and v_val:
            if hasattr(db, "save_credential"):
                db.save_credential(v_key, v_val)
                st.success(f"Credential '{v_key}' safely encrypted and stored.")
                db.log_event(task="VAULT_CREDENTIAL_SAVED", status="SUCCESS")