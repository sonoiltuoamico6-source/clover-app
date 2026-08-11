import logging

def get_page_config():
    return {
        "page_title": "Clover AI Enterprise OS",
        "page_icon": "🍀",
        "layout": "wide",
        "initial_sidebar_state": "expanded"
    }

def init_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.FileHandler("clover_enterprise.log"), logging.StreamHandler()]
    )