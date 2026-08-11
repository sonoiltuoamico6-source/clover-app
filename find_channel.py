import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("SLACK_BOT_TOKEN")

headers = {"Authorization": f"Bearer {token}"}
response = requests.get("https://slack.com/api/conversations.list", headers=headers)
data = response.json()

if data.get("ok"):
    print("Available Channels in your Slack Workspace:")
    for channel in data.get("channels", []):
        print(f"Name: #{channel['name']} --> ID: {channel['id']}")
else:
    print(f"Error: {data.get('error')}")