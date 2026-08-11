import os
import requests
import logging

class EnterpriseSlackNotifier:
    def __init__(self):
        self.token = os.getenv("SLACK_BOT_TOKEN")
        self.default_channel = os.getenv("SLACK_CHANNEL_ID", "C0BL0NP8ABD")
        self.api_url = "https://slack.com/api/chat.postMessage"

    def send_risk_alert(self, sentiment_text, risk_tag, customer_email="Unknown"):
        if not self.token:
            logging.error("Slack Bot Token is missing.")
            return False

        payload = {
            "channel": self.default_channel,
            "text": f"🚨 *Clover AI Sentiment Alert [{risk_tag}]*",
            "blocks": [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*🚨 High-Risk Sentiment Detected*\n*Risk Level:* `{risk_tag}`\n*Customer:* {customer_email}"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"> {sentiment_text}"
                    }
                },
                {
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "View in HubSpot"},
                            "url": "https://app.hubspot.com",
                            "style": "primary"
                        }
                    ]
                }
            ]
        }

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=10)
            res_data = response.json()
            if not res_data.get("ok"):
                logging.error(f"Slack API Error: {res_data.get('error')}")
                return False
            print("DEBUG: Enterprise Slack alert block delivered successfully.")
            return True
        except Exception as e:
            logging.error(f"Network error while triggering Slack alert: {e}")
            return False