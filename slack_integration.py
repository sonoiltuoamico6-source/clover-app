import os
import requests
from dotenv import load_dotenv

load_dotenv()

SLACK_TOKEN = os.getenv("SLACK_BOT_TOKEN")
DEFAULT_CHANNEL = os.getenv("SLACK_CHANNEL_ID")

def send_slack_message(message, channel=None):
    """Sends a dynamic message to a Slack channel using the Bot API."""
    if not SLACK_TOKEN:
        print("DEBUG: SLACK_BOT_TOKEN is missing from environment variables.")
        return False
        
    target_channel = channel or DEFAULT_CHANNEL
    if not target_channel:
        print("DEBUG: No Slack channel specified.")
        return False

    url = "https://slack.com/api/chat.postMessage"
    headers = {
        "Authorization": f"Bearer {SLACK_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "channel": target_channel,
        "text": message
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=5)
        data = response.json()
        if data.get("ok"):
            print("DEBUG: Slack message sent successfully.")
            return True
        else:
            print(f"DEBUG: Slack API Error: {data.get('error')}")
            return False
    except Exception as e:
        print(f"DEBUG: Failed to connect to Slack API: {e}")
        return False