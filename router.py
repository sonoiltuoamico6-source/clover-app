import os
import requests
import db  
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from slack_notifier import EnterpriseSlackNotifier

load_dotenv()

# --- THE TOOL LAYER ---
class CRMClient:
    def __init__(self):
        self.token = os.getenv("HUBSPOT_ACCESS_TOKEN")
        self.headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        self.base_url = "https://api.hubapi.com/crm/v3/objects/contacts"

    def sync_lead(self, payload):
        email = payload.get("email")
        if not email or "@" not in email:
            return "Error: Invalid email format provided."
        
        try:
            response = requests.post(self.base_url, json={"properties": payload}, headers=self.headers, timeout=10)
            response.raise_for_status()
            return "SUCCESS: Lead synchronized to Clover CRM."
        except requests.exceptions.RequestException as e:
            return f"FAILED: CRM sync error: {str(e)}"

    def get_latest_leads(self):
        try:
            response = requests.get(f"{self.base_url}?limit=5&sort=-createdate", headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json().get("results", [])
        except requests.exceptions.RequestException:
            return "Error: Could not fetch leads."

# --- THE BRAIN LAYER ---
class AgenticRouter:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY") or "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"
        self.llm = ChatGroq(groq_api_key=api_key, model_name="llama-3.3-70b-versatile")
        self.client = CRMClient()
        self.slack_notifier = EnterpriseSlackNotifier()

    def enrich_lead_data(self, company_name):
        """Feature 6: AI-Powered Lead Enrichment"""
        prompt = ChatPromptTemplate.from_template("""
            You are a B2B sales intelligence engine. For the company '{company}', 
            provide a short 1-sentence estimated industry profile, expected company size, 
            and primary business focus. Keep it concise.
        """)
        chain = prompt | self.llm
        result = chain.invoke({"input": company_name, "company": company_name})
        return result.content
        
    def execute_recovery_dispatcher(self, contact_name, company_name):
        """Shark-Level Feature: Autonomous Pipeline Recovery & Outreach Dispatcher"""
        db.log_event(task="Recovery Dispatcher", status="STARTED", risk_level="RED")
        recovery_email = self.generate_follow_up(contact_name, company_name)
        db.log_event(task="Recovery Dispatcher", status="COMPLETED", risk_level="YELLOW")
        return {
            "status": "SUCCESS",
            "target_contact": contact_name,
            "company": company_name,
            "dispatched_email": recovery_email
        }
        
    def predict_deal_win_rate(self, deal_metrics):
        """Feature 9: AI-Powered Win-Rate & Deal Velocity Predictor"""
        prompt = ChatPromptTemplate.from_template("""
            You are a senior enterprise sales director and predictive analytics engine. 
            Analyze the following deal metrics and predict its win probability (0-100%), 
            identify the primary bottleneck, and provide 1 concrete action to accelerate the deal.
            Deal Metrics: {metrics}
        """)
        chain = prompt | self.llm
        result = chain.invoke({"metrics": deal_metrics})
        return result.content

    def generate_follow_up(self, contact_name, company_name):
        """Feature 7: Smart Follow-Up Generator"""
        prompt = ChatPromptTemplate.from_template("""
            You are an expert B2B sales copywriter. Write a short, engaging, 
            and professional follow-up email for a lead named {name} who works at {company}. 
            Focus on offering value and modern tech efficiency. Keep it under 4 sentences.
        """)
        chain = prompt | self.llm
        result = chain.invoke({"name": contact_name, "company": company_name})
        return result.content

    def analyze_pipeline_risk(self, deal_data_summary):
        """Feature 8: Automated Deal Pipeline Risk Analyzer"""
        prompt = ChatPromptTemplate.from_template("""
            You are a senior revenue operations analyst. Analyze the following pipeline summary 
            and categorize the overall deal health as 'LOW RISK', 'MEDIUM RISK', or 'HIGH RISK', 
            followed by a 1-sentence justification and a recommended next action.
            Pipeline Data: {data}
        """)
        chain = prompt | self.llm
        result = chain.invoke({"data": deal_data_summary})
        return result.content

    def analyze_sentiment(self, customer_message):
        """Shark-Level Feature: Real-Time Sentiment & Tone Intelligence"""
        prompt = ChatPromptTemplate.from_template("""
            You are an advanced B2B sentiment and churn-risk analyzer. Analyze the customer message below 
            and categorize their sentiment strictly as 'POSITIVE', 'NEUTRAL', 'FRUSTRATED', or 'URGENT', 
            followed by a 1-sentence behavioral breakdown.
            Customer Message: {message}
        """)
        chain = prompt | self.llm
        result = chain.invoke({"message": customer_message})
        return result.content

    def score_and_route_lead(self, lead_data):
        """Feature 10: AI-Powered Inbound Lead Scoring & Routing"""
        prompt = ChatPromptTemplate.from_template("""
            You are an advanced B2B revenue operations lead-scoring engine. 
            Analyze the following inbound lead data, assign a priority score from 1 to 100, 
            categorize them as 'HOT', 'WARM', or 'COLD', and recommend the optimal routing action.
            Lead Data: {data}
        """)
        chain = prompt | self.llm
        result = chain.invoke({"data": lead_data})
        return result.content

    def analyze_churn_risk(self, customer_usage_data):
        """Feature 11: AI-Powered Churn Risk & Retention Playbook Generator"""
        prompt = ChatPromptTemplate.from_template("""
            You are an expert customer success and retention analyst. Analyze the following customer usage data, 
            determine their churn risk status as 'LOW', 'MEDIUM', or 'HIGH', and provide 1 targeted retention action 
            to prevent cancellation.
            Customer Data: {data}
        """)
        chain = prompt | self.llm
        result = chain.invoke({"data": customer_usage_data})
        return result.content
    
    def execute_agentic_task(self, task_name, payload):
        """Bridge for app.py to call CRM and pipeline tasks directly with robust database logging."""
        if task_name == "get_latest_leads":
            db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
            result = self.client.get_latest_leads()
            db.log_event(task=task_name, status="COMPLETED", risk_level="GREEN")
            return result
            
        elif task_name == "enrich_lead":
            db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
            result = self.enrich_lead_data(payload.get("company", "Unknown"))
            db.log_event(task=task_name, status="COMPLETED", risk_level="GREEN")
            return result
            
        elif task_name == "generate_follow_up":
            db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
            result = self.generate_follow_up(payload.get("name", "Client"), payload.get("company", "Company"))
            db.log_event(task=task_name, status="COMPLETED", risk_level="GREEN")
            return result
            
        elif task_name == "analyze_risk":
            db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
            risk_result = self.analyze_pipeline_risk(payload.get("summary", "Standard Pipeline Data"))
            
            tag = "GREEN"
            if "HIGH RISK" in risk_result.upper():
                tag = "RED"
            elif "MEDIUM RISK" in risk_result.upper():
                tag = "YELLOW"
                
            db.log_event(task=task_name, status="COMPLETED", risk_level=tag)
            return {"analysis": risk_result, "tag": tag}
            
        elif task_name == "pipeline_health_summary":
            db.log_event(task=task_name, status="STARTED", risk_level="YELLOW")
            db.log_event(task="Pipeline Health Check", status="COMPLETED", risk_level="YELLOW")
            return {
                "status": "SUCCESS", 
                "summary": "Pipeline active. 2 deals require attention due to stalled engagement over 30 days."
            }
            
        elif task_name == "analyze_sentiment":
            db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
            message = payload.get("message", "No message provided.")
            sentiment_result = self.analyze_sentiment(message)
            
            tag = "GREEN"
            if "FRUSTRATED" in sentiment_result.upper() or "URGENT" in sentiment_result.upper():
                tag = "RED"
            elif "NEUTRAL" in sentiment_result.upper():
                tag = "YELLOW"
                
            db.log_event(task=task_name, status="COMPLETED", risk_level=tag)
            
            # Enterprise Slack Notification Hook
            if tag in ["RED", "YELLOW"]:
                print(f"DEBUG: Triggering Enterprise Slack alert hook for {tag} risk level...")
                self.slack_notifier.send_risk_alert(
                    sentiment_text=sentiment_result,
                    risk_tag=tag,
                    customer_email=payload.get("email", "Inbound Customer")
                )

            return {"sentiment_analysis": sentiment_result, "risk_tag": tag}
            
        elif task_name == "predict_win_rate":
            db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
            metrics = payload.get("metrics", "Standard Deal Stage: Evaluation, Age: 15 days")
            prediction_result = self.predict_deal_win_rate(metrics)
            
            tag = "GREEN"
            if "low" in prediction_result.lower() or "risk" in prediction_result.lower():
                tag = "YELLOW"
                
            db.log_event(task=task_name, status="COMPLETED", risk_level=tag)
            return {"prediction": prediction_result, "tag": tag}
            
        elif task_name == "score_lead":
            db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
            lead_info = payload.get("data", "Name: John Doe, Email: john@enterprise.com")
            score_result = self.score_and_route_lead(lead_info)
            
            tag = "GREEN"
            if "HOT" in score_result.upper():
                tag = "RED"
            elif "WARM" in score_result.upper():
                tag = "YELLOW"
                
            db.log_event(task=task_name, status="COMPLETED", risk_level=tag)
            return {"scoring_result": score_result, "tag": tag}
            
        elif task_name == "analyze_churn":
            db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
            usage_info = payload.get("data", "Active users: 10, Login frequency: Daily")
            churn_result = self.analyze_churn_risk(usage_info)
            
            tag = "GREEN"
            if "HIGH" in churn_result.upper():
                tag = "RED"
            elif "MEDIUM" in churn_result.upper():
                tag = "YELLOW"
                
            db.log_event(task=task_name, status="COMPLETED", risk_level=tag)
            return {"churn_analysis": churn_result, "tag": tag}

        db.log_event(task=task_name, status="UNKNOWN_TASK", risk_level="RED")
        return {"status": "ERROR", "message": f"Unknown task: {task_name}"}

    def process_user_intent(self, user_input, chat_history):
        prompt = ChatPromptTemplate.from_template("""
            You are Clover, a CRM AI Agent. Analyze the request and return ONLY one word: 
            'sync' (to save lead), 'fetch' (to see leads), or 'chat' (for general talk).
            Request: {input}
        """)
        chain = prompt | self.llm
        decision = chain.invoke({"input": user_input}).content.lower()
        return decision

    def execute_task(self, decision, user_input):
        task_name = decision 
        db.log_event(task=task_name, status="STARTED", risk_level="GREEN")
        
        if "sync" in decision:
            result = self.client.sync_lead({"email": "client@example.com"})
        elif "fetch" in decision:
            result = self.client.get_latest_leads()
        else:
            db.log_event(task=task_name, status="COMPLETED", risk_level="GREEN")
            return {"action": "chat", "response": "How can I help your business grow today?"}
            
        db.log_event(task=task_name, status="COMPLETED", risk_level="GREEN")
        return {"action": decision, "response": result}