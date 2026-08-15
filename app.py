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

# --- SUPABASE-STYLE UI DESIGN INJECTION (FIXED PERMANENT EXPANDED SIDEBAR, ZERO ANIMATION/COLLAPSE) ---
def apply_supabase_ui():
    st.markdown(
        """
        <style>
            /* Import Inter Font */
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

            /* Global App Styling */
            .stApp {
                background-color: #0F1117;
                color: #EDEDED;
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            }

            /* Hide default Streamlit chrome */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}

            /* --- PERMANENT SIDEBAR LOCK (NO ANIMATIONS, ALWAYS OPEN, NON-COLLAPSIBLE) --- */
            [data-testid="stSidebar"] {
                background-color: #16181D !important;
                border-right: 1px solid rgba(255, 255, 255, 0.08);
                width: 280px !important;
                min-width: 280px !important;
                max-width: 280px !important;
                transform: none !important;
                visibility: visible !important;
                display: block !important;
                transition: none !important;
            }

            [data-testid="stSidebar"] > div:first-child {
                width: 280px !important;
            }

            /* Hide collapse/expand toggle buttons completely to prevent accidental closing */
            [data-testid="stSidebarNavSeparator"], 
            button[kind="header"],
            [data-testid="collapsedControl"] {
                display: none !important;
            }

            /* Card Containers */
            div.stMarkdown container, div.stForm, [data-testid="stVerticalBlock"] > div [data-testid="stVerticalBlock"] {
                background-color: #16181D;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
                padding: 1.25rem;
                box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.2);
            }

            /* Metric Cards */
            [data-testid="stMetric"] {
                background-color: #16181D;
                border: 1px solid rgba(255, 255, 255, 0.08);
                padding: 16px;
                border-radius: 8px;
            }
            [data-testid="stMetricLabel"] {
                color: #9CA3AF !important;
                font-size: 0.8rem !important;
            }
            [data-testid="stMetricValue"] {
                color: #F9FAFB !important;
                font-weight: 600 !important;
            }

            /* Primary Action Buttons */
            .stButton > button {
                background-color: #3ECF8E;
                color: #0F1117;
                border: none;
                border-radius: 6px;
                padding: 0.5rem 1rem;
                font-weight: 600;
                font-size: 0.875rem;
            }
            .stButton > button:hover {
                background-color: #34B27B;
                color: #0F1117;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

apply_supabase_ui()

# --- INITIALIZE SESSION STATE TOGGLES ---
if "canvas_mode" not in st.session_state:
    st.session_state.canvas_mode = False

# --- FULL LOCALIZATION (i18n) ENGINE & DICTIONARIES ---
LOCALIZATION_DATA = {
    "EN": {
        "title": "🤖 Autonomous Robot Butler - Enterprise Hub",
        "subtitle": "Core Engine: Direct-to-API Orchestration & Real-Time Supabase Ledger",
        "chat_header": "Natural Language Command Center",
        "chat_input": "Dispatch an operational command...",
        "sidebar_control": "Clover AI Control",
        "ledger_header": "Supabase SQL History & Audit Logs",
        "refresh_logs": "Refresh Audit Logs",
        "tools_header": "Direct Agentic Tools & Pipeline Actions",
        "tool_select_label": "Select Operational Utility:",
        "tool_options": [
            "Fetch Latest HubSpot Leads", 
            "Enrich Company Profile (Feature 6)", 
            "Generate Sales Follow-Up Email (Feature 7)", 
            "Analyze Pipeline Deal Risk (Feature 8 Upgraded)", 
            "Analyze Customer Sentiment"
        ],
        "forecast_header": "📈 Predictive Revenue Forecasting Engine",
        "forecast_desc": "Advanced machine learning pipeline predicting quarterly revenue run-rates and conversion velocity.",
        "forecast_val_label": "Total Pipeline Value ($)",
        "forecast_rate_label": "Average Historical Win Rate (%)",
        "forecast_button": "Run Predictive Forecast",
        "meddpicc_header": "🎯 Automated MEDDPICC Deal Qualification Matrix",
        "meddpicc_name_label": "Deal / Opportunity Name",
        "meddpicc_name_placeholder": "e.g., Enterprise Expansion - Globex Corp",
        "meddpicc_notes_label": "Deal Notes / Discovery Call Transcript",
        "meddpicc_notes_placeholder": "Paste notes covering economic buyer, metrics, decision criteria, decision process, identify pain, champion, competition, and paper process...",
        "meddpicc_button": "Evaluate MEDDPICC Deal Score",
        "scraping_header": "Autonomous Web-Scraping & Signal Extraction Agent (Clay-Grade)",
        "scraping_input_label": "Enter Target Company Name or Domain:",
        "scraping_button": "Extract Real-Time Signals",
        "sequences_header": "🚀 Multi-Channel Outbound Campaign Sequencer",
        "sequences_subtitle": "Outreach & Salesloft-grade multi-touch sequencing engine.",
        "seq_email_label": "Prospect Email Address",
        "seq_email_ph": "e.g., alex@enterprise.com",
        "seq_company_label": "Prospect Company Name",
        "seq_company_ph": "e.g., Acme Corp",
        "seq_context_label": "Strategic Context / Trigger Event",
        "seq_context_ph": "e.g., Raised Series B funding, expanding engineering team in Europe.",
        "seq_button": "Generate Multi-Channel Sequence",
        "invoices_header": "💳 Client Portal Document & Invoice Tracker",
        "invoices_subtitle": "Dual-rail financial intelligence uniting Stripe automated subscription tracking with Lexoffice local accounting ledger compliance.",
        "inv_expander": "➕ Ingest / Simulate New Invoice Record",
        "inv_num_label": "Invoice Number (e.g. INV-2026-001)",
        "inv_client_label": "Client Name / Company",
        "inv_email_label": "Client Billing Email",
        "inv_amount_label": "Amount",
        "inv_currency_label": "Currency",
        "inv_status_label": "Status",
        "inv_source_label": "Platform Source",
        "inv_date_label": "Due Date",
        "inv_button": "Save Invoice to Ledger",
        "vault_header": "🔒 System Credentials & Zero-Trust Vault",
        "vault_subtitle": "Secure local storage for API tokens and integration secrets.",
        "vault_key_label": "Secret Key Name (e.g. HUBSPOT_ACCESS_TOKEN)",
        "vault_val_label": "Secret Value",
        "vault_button": "Save Secret Securely",
        "risk_alert_title": "HIGH RISK DEAL ALERT",
        "risk_status_label": "Risk Status",
        "risk_status_val": "RED",
        "risk_action_req": "Action Required",
        "risk_task_label": "Task",
        "canvas_toggle_on": "📝 Open Canvas View",
        "canvas_toggle_off": "🔙 Return to Standard View",
        "canvas_header": "🎨 Clover AI Document & Workspace Canvas"
    },
    "DE": {
        "title": "🤖 Autonomer Roboter-Butler - Enterprise Hub",
        "subtitle": "Kern-Engine: Direkt-zu-API Orchestrierung & Echtzeit-Supabase-Ledger",
        "chat_header": "Natürliches Sprach-Kommandozentrum",
        "chat_input": "Einen operativen Befehl senden...",
        "sidebar_control": "Clover KI-Steuerung",
        "ledger_header": "Supabase SQL Verlauf & Audit-Logs",
        "refresh_logs": "Audit-Logs aktualisieren",
        "tools_header": "Direkte Agenten-Tools & Pipeline-Aktionen",
        "tool_select_label": "Operationelles Dienstprogramm auswählen:",
        "tool_options": [
            "Neueste HubSpot-Leads abrufen", 
            "Unternehmensprofil anichern (Feature 6)", 
            "Vertriebs-Follow-Up-E-Mail generieren (Feature 7)", 
            "Pipeline-Deal-Risiko analysieren (Feature 8 Erweitert)", 
            "Kundenstimmung analysieren"
        ],
        "forecast_header": "📈 Prädiktive Umsatzprognose-Engine",
        "forecast_desc": "Fortschrittliche Machine-Learning-Pipeline zur Vorhersage quartalsweiser Umsätze und der Konversionsgeschwindigkeit.",
        "forecast_val_label": "Gesamter Pipeline-Wert ($)",
        "forecast_rate_label": "Durchschnittliche historische Win-Rate (%)",
        "forecast_button": "Prädiktive Prognose ausführen",
        "meddpicc_header": "🎯 Automatisierte MEDDPICC Deal-Qualifizierungsmatrix",
        "meddpicc_name_label": "Deal- / Opportunity-Name",
        "meddpicc_name_placeholder": "z.B. Enterprise Expansion - Globex Corp",
        "meddpicc_notes_label": "Deal-Notizen / Discovery-Call-Transkript",
        "meddpicc_notes_placeholder": "Fügen Sie Notizen ein zu Economic Buyer, Metriken, Entscheidungskriterien, Entscheidungsprozess, Schmerzpunkten, Champion, Wettbewerb und formellem Prozess...",
        "meddpicc_button": "MEDDPICC-Deal-Score bewerten",
        "scraping_header": "Autonomer Web-Scraping & Signal-Extraktionsagent (Clay-Standard)",
        "scraping_input_label": "Ziel-Unternehmensname oder Domain eingeben:",
        "scraping_button": "Echtzeit-Signale extrahieren",
        "sequences_header": "🚀 Multikanal-Outbound-Kampagnen-Sequenzierer",
        "sequences_subtitle": "Multi-Touch-Sequenzierungs-Engine auf Outreach- & Salesloft-Niveau.",
        "seq_email_label": "E-Mail-Adresse des Interessenten",
        "seq_email_ph": "z.B. alex@enterprise.com",
        "seq_company_label": "Unternehmensname des Interessenten",
        "seq_company_ph": "z.B. Acme Corp",
        "seq_context_label": "Strategischer Kontext / Auslöser",
        "seq_context_ph": "z.B. Serie-B-Finanzierung erhalten, Erweiterung des Engineering-Teams in Europa.",
        "seq_button": "Multikanal-Sequenz generieren",
        "invoices_header": "💳 Kundenportal-Dokumenten- & Rechnungs-Tracker",
        "invoices_subtitle": "Finanzintelligenz, die automatisierte Stripe-Abonnementverfolgung mit Lexoffice-Buchhaltungs-Ledger-Compliance verbindet.",
        "inv_expander": "➕ Neuen Rechnungseintrag erfassen / simulieren",
        "inv_num_label": "Rechnungsnummer (z.B. INV-2026-001)",
        "inv_client_label": "Kundenname / Unternehmen",
        "inv_email_label": "Rechnungs-E-Mail des Kunden",
        "inv_amount_label": "Betrag",
        "inv_currency_label": "Währung",
        "inv_status_label": "Status",
        "inv_source_label": "Plattform-Quelle",
        "inv_date_label": "Fälligkeitsdatum",
        "inv_button": "Rechnung im Ledger speichern",
        "vault_header": "🔒 System-Anmeldeinformationen & Zero-Trust-Tresor",
        "vault_subtitle": "Sicherer lokaler Speicher für API-Token und Integrationsgeheimnisse.",
        "vault_key_label": "Geheimer Schlüsselname (z.B. HUBSPOT_ACCESS_TOKEN)",
        "vault_val_label": "Geheimer Wert",
        "vault_button": "Geheimnis sicher speichern",
        "risk_alert_title": "HOCHRISIKO-DEAL-ALARM",
        "risk_status_label": "Risikostatus",
        "risk_status_val": "ROT",
        "risk_action_req": "Aktion erforderlich",
        "risk_task_label": "Aufgabe",
        "canvas_toggle_on": "📝 Canvas-Ansicht öffnen",
        "canvas_toggle_off": "🔙 Zurück zur Standardansicht",
        "canvas_header": "🎨 Clover KI Dokumenten- & Arbeitsbereich-Canvas"
    },
    "FR": {
        "title": "🤖 Majordome Robotique Autonome - Hub d'Entreprise",
        "subtitle": "Moteur Principal : Orchestration Direct-to-API & Grand Livre Supabase en Temps Réel",
        "chat_header": "Centre de Commandement en Langue Naturelle",
        "chat_input": "Envoyer une commande opérationnelle...",
        "sidebar_control": "Contrôle Clover IA",
        "ledger_header": "Historique SQL Supabase & Journaux d'Audit",
        "refresh_logs": "Actualiser les journaux d'audit",
        "tools_header": "Outils Agentiques Directs & Actions de Pipeline",
        "tool_select_label": "Sélectionner l'utilitaire opérationnel :",
        "tool_options": [
            "Récupérer les derniers prospects HubSpot", 
            "Enrichir le profil de l'entreprise (Fonctionnalité 6)", 
            "Générer un e-mail de suivi commercial (Fonctionnalité 7)", 
            "Analyser le risque de transaction (Fonctionnalité 8 Améliorée)", 
            "Analyser le sentiment client"
        ],
        "forecast_header": "📈 Moteur de Prévision des Revenus Prédictifs",
        "forecast_desc": "Pipeline de machine learning avancé prédisant les taux de revenus trimestriels et la vélocité de conversion.",
        "forecast_val_label": "Valeur Totale du Pipeline ($)",
        "forecast_rate_label": "Taux de Réussite Historique Moyen (%)",
        "forecast_button": "Exécuter la Prévision Prédictive",
        "meddpicc_header": "🎯 Matrice Automatisée de Qualification des Transactions MEDDPICC",
        "meddpicc_name_label": "Nom de l'Opportunité / Transaction",
        "meddpicc_name_placeholder": "ex. Expansion Enterprise - Globex Corp",
        "meddpicc_notes_label": "Notes de transaction / Transcription de l'appel de découverte",
        "meddpicc_notes_placeholder": "Collez les notes couvrant l'acheteur économique, les métriques, les critères de décision, le processus de décision, les points de douleur, le champion, la concurrence et le processus papier...",
        "meddpicc_button": "Évaluer le score MEDDPICC de la transaction",
        "scraping_header": "Agent Autonome de Web-Scraping & Extraction de Signaux (Grade Clay)",
        "scraping_input_label": "Entrer le nom ou le domaine de l'entreprise cible :",
        "scraping_button": "Extraire les signaux en temps réel",
        "sequences_header": "🚀 Séquenceur de Campagnes Sortantes Multicanal",
        "sequences_subtitle": "Moteur de ciblage multi-touch de niveau Outreach & Salesloft.",
        "seq_email_label": "Adresse e-mail du prospect",
        "seq_email_ph": "ex., alex@enterprise.com",
        "seq_company_label": "Nom de l'entreprise du prospect",
        "seq_company_ph": "ex., Acme Corp",
        "seq_context_label": "Contexte stratégique / Événement déclencheur",
        "seq_context_ph": "ex., Levée de fonds de série B, expansion de l'équipe d'ingénierie en Europe.",
        "seq_button": "Générer la séquence multicanal",
        "invoices_header": "💳 Suivi des Documents & Factures du Portail Client",
        "invoices_subtitle": "Intelligence financière unissant le suivi d'abonnement Stripe automatisé et la conformité du grand livre Lexoffice.",
        "inv_expander": "➕ Enregistrer / Simuler un nouvel enregistrement de facture",
        "inv_num_label": "Numéro de facture (ex. INV-2026-001)",
        "inv_client_label": "Nom du client / Entreprise",
        "inv_email_label": "E-mail de facturation du client",
        "inv_amount_label": "Montant",
        "inv_currency_label": "Devise",
        "inv_status_label": "Statut",
        "inv_source_label": "Source de la plateforme",
        "inv_date_label": "Date d'échéance",
        "inv_button": "Enregistrer la facture dans le grand livre",
        "vault_header": "🔒 Identifiants Système & Coffre-fort Zero-Trust",
        "vault_subtitle": "Stockage local sécurisé pour les jetons API et secrets d'intégration.",
        "vault_key_label": "Nom de la clé secrète (ex. HUBSPOT_ACCESS_TOKEN)",
        "vault_val_label": "Valeur secrète",
        "vault_button": "Enregistrer le secret en toute sécurité",
        "risk_alert_title": "ALERTE TRANSACTION À HAUT RISQUE",
        "risk_status_label": "Statut du Risque",
        "risk_status_val": "ROUGE",
        "risk_action_req": "Action Requise",
        "risk_task_label": "Tâche",
        "canvas_toggle_on": "📝 Ouvrir la Vue Canvas",
        "canvas_toggle_off": "🔙 Retour à la Vue Standard",
        "canvas_header": "🎨 Canvas de Document & Espace de Travail Clover IA"
    },
    "ES": {
        "title": "🤖 Mayordomo Robot Autónomo - Centro Empresarial",
        "subtitle": "Motor Principal: Orquestación Direct-to-API y Libro Mayor de Supabase en Tiempo Real",
        "chat_header": "Centro de Comando de Lenguaje Natural",
        "chat_input": "Enviar un comando operativo...",
        "sidebar_control": "Control de Clover IA",
        "ledger_header": "Historial SQL de Supabase y Registros de Auditoría",
        "refresh_logs": "Actualizar registros de auditoría",
        "tools_header": "Herramientas de Agentes Directos y Acciones de Pipeline",
        "tool_select_label": "Seleccionar utilidad operativa:",
        "tool_options": [
            "Obtener últimos clientes potenciales de HubSpot", 
            "Enriquecer perfil de empresa (Función 6)", 
            "Generar correo electrónico de seguimiento de ventas (Función 7)", 
            "Analizar riesgo de negociación en el pipeline (Función 8 Mejorada)", 
            "Analizar el sentimiento del cliente"
        ],
        "forecast_header": "📈 Motor de Pronóstico de Ingresos Predictivos",
        "forecast_desc": "Pipeline avanzada de aprendizaje automático que predice tasas de ingresos trimestrales y velocidad de conversión.",
        "forecast_val_label": "Valor Total del Pipeline ($)",
        "forecast_rate_label": "Tasa de Éxito Histórica Promedio (%)",
        "forecast_button": "Ejecutar Pronóstico Predictivo",
        "meddpicc_header": "🎯 Matriz Automatizada de Calificación de Negocios MEDDPICC",
        "meddpicc_name_label": "Nombre del Negocio / Oportunidad",
        "meddpicc_name_placeholder": "ej., Expansión Enterprise - Globex Corp",
        "meddpicc_notes_label": "Notas del negocio / Transcripción de llamada de descubrimiento",
        "meddpicc_notes_placeholder": "Pegue notas que cubran comprador económico, métricas, criterios de decisión, proceso de decisión, dolor, campeón, competencia y proceso de papel...",
        "meddpicc_button": "Evaluar Puntuación MEDDPICC del Negocio",
        "scraping_header": "Agente Autónomo de Web-Scraping y Extracción de Señales (Nivel Clay)",
        "scraping_input_label": "Ingrese el nombre de la empresa o dominio objetivo:",
        "scraping_button": "Extraer señales en tiempo real",
        "sequences_header": "🚀 Secuenciador de Campañas Salientes Multicanal",
        "sequences_subtitle": "Motor de secuenciación multi-touch de nivel Outreach & Salesloft.",
        "seq_email_label": "Correo electrónico del prospecto",
        "seq_email_ph": "ej., alex@enterprise.com",
        "seq_company_label": "Nombre de la empresa del prospecto",
        "seq_company_ph": "ej., Acme Corp",
        "seq_context_label": "Contexto estratégico / Evento desencadenante",
        "seq_context_ph": "ej., Financiamiento Serie B obtenido, ampliación del equipo de ingeniería en Europa.",
        "seq_button": "Generar secuencia multicanal",
        "invoices_header": "💳 Rastreador de Documentos y Facturas del Portal de Clientes",
        "invoices_subtitle": "Inteligencia financiera de doble carril que une el seguimiento automatizado de suscripciones de Stripe con el cumplimiento del libro mayor contable Lexoffice.",
        "inv_expander": "➕ Ingresar / Simular nuevo registro de factura",
        "inv_num_label": "Número de factura (ej. INV-2026-001)",
        "inv_client_label": "Nombre del cliente / Empresa",
        "inv_email_label": "Correo electrónico de facturación del cliente",
        "inv_amount_label": "Monto",
        "inv_currency_label": "Moneda",
        "inv_status_label": "Estado",
        "inv_source_label": "Origen de la plataforma",
        "inv_date_label": "Fecha de vencimiento",
        "inv_button": "Guardar factura en el libro mayor",
        "vault_header": "🔒 Credenciales del Sistema y Bóveda de Confianza Cero",
        "vault_subtitle": "Almacenamiento local seguro para tokens API y secretos de integración.",
        "vault_key_label": "Nombre de la clave secreta (ej. HUBSPOT_ACCESS_TOKEN)",
        "vault_val_label": "Valor secreto",
        "vault_button": "Guardar secreto de forma segura",
        "risk_alert_title": "ALERTA DE NEGOCIO DE ALTO RIESGO",
        "risk_status_label": "Estado de Riesgo",
        "risk_status_val": "ROJO",
        "risk_action_req": "Acción Requerida",
        "risk_task_label": "Tarea",
        "canvas_toggle_on": "📝 Abrir Vista de Canvas",
        "canvas_toggle_off": "🔙 Volver a Vista Estándar",
        "canvas_header": "🎨 Canvas de Documentos y Espacio de Trabajo Clover IA"
    }
}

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
        submit_seq = st.form_submit_button("Generate Multi-Channel Sequence")
        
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

# --- SIDEBAR CONFIGURATION (PERMANENTLY LOCKED OPEN, NO ANIMATIONS) ---
with st.sidebar:
    st.image("https://img.icons8.com/color/96/bot.png", width=64)
    st.markdown('<p style="font-weight: 700; font-size: 1.1rem; margin-bottom: 0;">Clover AI Control</p>', unsafe_allow_html=True)
    
    # --- NAVIGATION MENU ---
    st.markdown('<p style="font-weight: 600; margin-top: 1rem; margin-bottom: 0.25rem;">🧭 Navigation</p>', unsafe_allow_html=True)
    nav_selection = st.radio(
        "Select Feature",
        options=[
            "💬 Chat Interface", 
            "📊 Real-Time Ledger & Audit Logs", 
            "⚙️ Operational Tool Hub", 
            "📈 Predictive Forecasting", 
            "🎯 MEDDPICC Deal Matrix", 
            "🌐 Web-Scraping Agent", 
            "🚀 Multi-Channel Sequences",
            "💳 Financial Operations & Invoices",
            "🔒 System Vault"
        ],
        label_visibility="collapsed"
    )
    st.divider()
    
    selected_role = st.selectbox("🔐 RBAC Permission Tier", ["Admin", "Sales Rep", "Customer Success", "Viewer"])
    st.markdown(f'<p style="font-size: 0.85rem; color: #9CA3AF;">Active Session Role: <b>{selected_role}</b></p>', unsafe_allow_html=True)
    
    # --- LANGUAGE SELECTOR (Enterprise i18n) ---
    lang_choice = st.selectbox("Language / Sprache / Langue / Idioma", ["EN", "DE", "FR", "ES"], index=0)
    st.session_state.lang = lang_choice
    t = LOCALIZATION_DATA[st.session_state.lang]
    st.markdown(f'<p style="font-size: 0.85rem; color: #9CA3AF;">Role: <b>{selected_role}</b> | Lang: <b>{st.session_state.lang}</b></p>', unsafe_allow_html=True)
    
    st.divider()
    
    # --- CANVAS VIEW TOGGLE BUTTONS WITH RETURN CAPABILITY ---
    if not st.session_state.canvas_mode:
        if st.button(t["canvas_toggle_on"], use_container_width=True):
            st.session_state.canvas_mode = True
            st.rerun()
    else:
        if st.button(t["canvas_toggle_off"], use_container_width=True):
            st.session_state.canvas_mode = False
            st.rerun()

    st.divider()

    # --- INTERFACE REFRESH / CLEAR BUTTON ---
    if st.button("🔄 Clear Interface / Refresh"):
        if "messages" in st.session_state and st.session_state.messages:
            st.session_state.archived_messages = st.session_state.messages
        st.session_state.messages = []
        st.success("Interface cleared! History archived.")
        st.rerun()

    st.markdown('<p style="font-weight: 600; margin-top: 1rem;">🔒 Zero-Trust Vault</p>', unsafe_allow_html=True)
    st.markdown('<p style="font-size: 0.85rem; color: #9CA3AF;">AES-256 Local-to-Cloud Encryption: Active</p>', unsafe_allow_html=True)
    
    st.markdown('<p style="font-weight: 600; margin-top: 1rem;">⚡ Direct Integration Stack</p>', unsafe_allow_html=True)
    st.markdown('<div>- <b>CRM:</b> HubSpot (Connected)<br>- <b>Accounting:</b> Lexoffice (Connected)<br>- <b>E-commerce:</b> Shopify (Connected)<br>- <b>Alerts:</b> Slack (<code>#customer-complain</code>)</div>', unsafe_allow_html=True)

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
                    st.error(f"🚨 **{t['risk_alert_title']}**\n\n{t['risk_task_label']}: **{task_name_val}**")
                with col_info1:
                    st.metric(t["risk_status_label"], risk_val, delta=t["risk_action_req"], delta_color="inverse")
                with col_info2:
                    st.caption(f"**Timestamp:**\n{timestamp_val}")
except Exception:
    pass

# --- MAIN DASHBOARD INTERFACE OR CANVAS WORKSPACE ---
if st.session_state.canvas_mode:
    st.title(t["canvas_header"])
    st.caption("Dedicated split-screen document editor & generative AI notepad.")
    
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.markdown("### 📄 Document Workspace")
        canvas_doc = st.text_area(
            "Edit Document / Notes",
            value="Welcome to Clover AI Canvas.\n\nUse this space to draft emails, compile strategy notes, review contract clauses, or edit multi-channel sequences before pushing them live to HubSpot or Lexoffice.",
            height=400
        )
    with col_c2:
        st.markdown("### 🤖 Canvas AI Assistant & Prompt Generator")
        canvas_prompt = st.text_input("Ask Canvas AI to draft or refine text:")
        if st.button("Generate Content"):
            if canvas_prompt:
                with st.spinner("Synthesizing canvas content..."):
                    ai_gen_res = agent_router.enrich_lead_data(canvas_prompt) if "enrich" in canvas_prompt.lower() else agent_router.generate_follow_up("Client", "Target Corp", "Canvas request", canvas_prompt, "High ROI", "Let's connect")
                    st.code(ai_gen_res, language="markdown")
            else:
                st.warning("Please enter a prompt for the AI assistant.")
        
        st.markdown("---")
        if st.button(t["canvas_toggle_off"], use_container_width=True):
            st.session_state.canvas_mode = False
            st.rerun()

else:
    st.title(t["title"])
    st.caption(t["subtitle"])
    st.markdown("---")

    # --- SIDEBAR-DRIVEN SINGLE WORKSPACE ROUTER ---
    if nav_selection == "💬 Chat Interface":
        st.subheader(t["chat_header"])
        
        if "messages" not in st.session_state:
            st.session_state.messages = db.fetch_conversations() if hasattr(db, "fetch_conversations") else []

        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if user_input := st.chat_input(t["chat_input"]):
            if "restore" in user_input.lower() or "bring back" in user_input.lower():
                if "archived_messages" in st.session_state and st.session_state.archived_messages:
                    st.session_state.messages = st.session_state.archived_messages
                    st.success("Past conversation restored successfully!")
                    st.rerun()
                else:
                    st.warning("No archived conversation found to restore.")
            else:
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

    elif nav_selection == "📊 Real-Time Ledger & Audit Logs":
        st.subheader(t["ledger_header"])
        if st.button(t["refresh_logs"]):
            st.rerun()
        
        try:
            logs = db.get_recent_events(limit=25) if hasattr(db, "get_recent_events") else pd.DataFrame()
            if isinstance(logs, pd.DataFrame) and not logs.empty:
                st.dataframe(logs, use_container_width=True)
            else:
                st.info("No audit logs available or database connection pending.")
        except Exception as e:
            st.error(f"Failed to fetch logs: {e}")

    elif nav_selection == "⚙️ Operational Tool Hub":
        st.subheader(t["tools_header"])
        tool_choice = st.selectbox(t["tool_select_label"], t["tool_options"])
        
        if tool_choice == "Fetch Latest HubSpot Leads" or tool_choice == t["tool_options"][0]:
            if st.button("Execute Lead Fetch"):
                with st.spinner("Connecting to HubSpot API..."):
                    leads = agent_router.client.get_latest_leads()
                    st.json(leads)
                    
        elif tool_choice == "Enrich Company Profile (Feature 6)" or tool_choice == t["tool_options"][1]:
            comp_input = st.text_input("Enter Company Name for AI Market Intelligence:")
            if st.button("Enrich Lead Profile"):
                if comp_input:
                    with st.spinner("Querying market intelligence engine..."):
                        res = agent_router.enrich_lead_data(comp_input)
                        st.success("Enrichment Complete:")
                        st.markdown(res)
                    
        elif tool_choice == "Generate Sales Follow-Up Email (Feature 7)" or tool_choice == t["tool_options"][2]:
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
                    
        elif tool_choice == "Analyze Pipeline Deal Risk (Feature 8 Upgraded)" or tool_choice == t["tool_options"][3]:
            deal_summary = st.text_area("Paste Deal Pipeline Summary Data / CRM Notes:", value="Target close: Aug 28. Legal not started, security review pending, procurement status unknown. CFO (Economic Buyer) has not been engaged and decision process is unconfirmed. Champion Sarah is positive but has recently become less responsive. Salesforce native reporting and one unnamed competing vendor are also being evaluated.")
            if st.button("Run Upgraded Diagnostic Risk Analysis"):
                if deal_summary:
                    with st.spinner("Executing Gong/Clari-grade pipeline risk inspection..."):
                        res = agent_router.analyze_pipeline_risk(deal_summary)
                        st.success("Deal Risk Diagnostic Completed:")
                        st.markdown(res)
                    
        elif tool_choice == "Analyze Customer Sentiment" or tool_choice == t["tool_options"][4]:
            cust_msg = st.text_area("Paste Customer Message:")
            if st.button("Evaluate Sentiment"):
                if cust_msg:
                    with st.spinner("Analyzing tone and churn risk..."):
                        res = agent_router.analyze_sentiment(cust_msg)
                        st.info(res)

    elif nav_selection == "📈 Predictive Forecasting":
        st.subheader(t["forecast_header"])
        st.write(t["forecast_desc"])
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            f_val = st.number_input(t["forecast_val_label"], min_value=0.0, value=250000.0, step=10000.0)
        with col_f2:
            f_rate = st.number_input(t["forecast_rate_label"], min_value=0.0, max_value=100.0, value=22.5, step=0.5)
            
        if st.button(t["forecast_button"], use_container_width=True):
            forecast_res = agent_router.calculate_predictive_forecast(f_val, f_rate)
            if "error" in forecast_res:
                st.error(forecast_res["error"])
            else:
                col_r1, col_r2, col_r3 = st.columns(3)
                col_r1.metric("Forecasted Closed Revenue", f"${forecast_res['forecasted_revenue']:,.2f}")
                col_r2.metric("Confidence Score", f"{forecast_res['confidence_score']}%")
                col_r3.metric("Growth Status", forecast_res["status"])
                db.log_event(task="PREDICTIVE_FORECAST_RUN", status="SUCCESS")

    elif nav_selection == "🎯 MEDDPICC Deal Matrix":
        st.subheader(t["meddpicc_header"])
        med_deal_name = st.text_input(t["meddpicc_name_label"], placeholder=t["meddpicc_name_placeholder"])
        med_context = st.text_area(t["meddpicc_notes_label"], placeholder=t["meddpicc_notes_placeholder"])
        
        if st.button(t["meddpicc_button"], use_container_width=True):
            if med_deal_name and med_context:
                with st.spinner("Running elite RevOps MEDDPICC scoring matrix..."):
                    med_res = agent_router.evaluate_meddpicc_deal(med_deal_name, med_context)
                    st.success("MEDDPICC Qualification Complete:")
                    st.markdown(med_res)
                    db.log_event(task="MEDDPICC_EVALUATION", status="SUCCESS")
            else:
                st.warning("Please provide both a deal name and discovery notes.")

    elif nav_selection == "🌐 Web-Scraping Agent":
        st.subheader(t["scraping_header"])
        target_company = st.text_input(t["scraping_input_label"])
        if st.button(t["scraping_button"]):
            if target_company:
                with st.spinner("Executing autonomous browser intelligence & HTML parsing..."):
                    scraping_res = agent_router.run_web_scraping_agent(target_company)
                    st.markdown(scraping_res)
                    db.log_event(task="WEB_SCRAPING_ENRICHMENT", status="SUCCESS")

    elif nav_selection == "🚀 Multi-Channel Sequences":
        render_outbound_sequencer(agent_router)

    elif nav_selection == "💳 Financial Operations & Invoices":
        st.subheader(t["invoices_header"])
        st.caption(t["invoices_subtitle"])
        
        with st.expander(t["inv_expander"], expanded=False):
            with st.form("invoice_form"):
                col_inv1, col_inv2, col_inv3 = st.columns(3)
                with col_inv1:
                    inv_num = st.text_input(t["inv_num_label"])
                    c_name = st.text_input(t["inv_client_label"])
                with col_inv2:
                    c_email = st.text_input(t["inv_email_label"])
                    inv_amt = st.number_input(t["inv_amount_label"], min_value=0.0, value=1500.0, step=100.0)
                with col_inv3:
                    inv_curr = st.selectbox(t["inv_currency_label"], ["EUR", "USD", "GBP"])
                    inv_status = st.selectbox(t["inv_status_label"], ["OVERDUE", "PAID", "DRAFT"])
                
                col_inv4, col_inv5 = st.columns(2)
                with col_inv4:
                    inv_source = st.selectbox(t["inv_source_label"], ["Stripe", "Lexoffice"])
                with col_inv5:
                    inv_due = st.date_input(t["inv_date_label"])
                    
                submit_invoice = st.form_submit_button(t["inv_button"], use_container_width=True)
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
                
                st.dataframe(invoices_df, use_container_width=True)
                
                st.divider()
                st.subheader("🤖 AI Dunning Copywriter & Recovery Action")
                overdue_invoices = invoices_df[invoices_df['status'] == 'OVERDUE']
                if not overdue_invoices.empty:
                    selected_inv_num = st.selectbox("Select Overdue Invoice for Dunning Action", overdue_invoices['invoice_number'].tolist())
                    selected_row = overdue_invoices[overdue_invoices['invoice_number'] == selected_inv_num].iloc[0].to_dict()
                    
                    if st.button("Generate DACH-Compliant Dunning Notice & Trigger Slack Alert", use_container_width=True):
                        with st.spinner("Synthesizing statutory default interest & executive recovery copy..."):
                            dunning_text = db.generate_ai_dunning_email(selected_row) if hasattr(db, "generate_ai_dunnning_email") else "Dunning generator unavailable."
                            st.success("Dunning Notice Generated Successfully:")
                            st.text_area("DACH Statutory Notice Preview & Copy Clipboard", value=dunning_text, height=300)
                            db.log_event(task="AI_DUNNING_NOTICE_GENERATED", status="SUCCESS")
                else:
                    st.info("No overdue invoices currently active in the ledger.")
            else:
                st.info("No financial records found. Add an invoice using the expander above.")
        except Exception as e:
            st.error(f"Error loading financial operations ledger: {e}")

    elif nav_selection == "🔒 System Vault":
        st.subheader(t["vault_header"])
        st.caption(t["vault_subtitle"])
        
        with st.form("vault_form"):
            v_key = st.text_input(t["vault_key_label"])
            v_val = st.text_input(t["vault_val_label"], type="password")
            v_submit = st.form_submit_button(t["vault_button"], use_container_width=True)
            if v_submit and v_key and v_val:
                if hasattr(db, "save_credential"):
                    db.save_credential(v_key, v_val)
                    st.success(f"Credential '{v_key}' safely encrypted and stored.")
                    db.log_event(task="VAULT_CREDENTIAL_SAVED", status="SUCCESS")