import base64
import requests
import json
import time

WEBHOOK_URL = "http://127.0.0.1:8000/webhook/voice-note"

# 1. A short, valid dummy base64 encoded OGG/Opus audio to satisfy Gemini audio parser
# This is a tiny empty OGG/Opus base64 payload
DUMMY_OGG_B64 = (
    "T2dnUwACAAAAAAAAAAAoIQAAAAAAAAB2d3R5AAAAAABvcHVzAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
)

def test_webhook():
    print("Simulating WhatsApp Voice Note Webhook...")
    
    payload = {
        "groupId": "123456789@g.us",
        "groupName": "Edoofa - Mock Student",
        "senderId": "233501234567@c.us",
        "timestamp": int(time.time()),
        "duration": 15,
        "audioBase64": DUMMY_OGG_B64
    }
    
    try:
        print(f"Sending POST request to: {WEBHOOK_URL}...")
        response = requests.post(WEBHOOK_URL, json=payload)
        print(f"Response Code: {response.status_code}")
        print(f"Response JSON: {json.dumps(response.json(), indent=2)}")
        print("\nWebhook triggered successfully! Check your running FastAPI server console to view the LangGraph execution path!")
    except Exception as e:
        print(f"Webhook request failed: {e}")
        print("Make sure your FastAPI server is running on http://127.0.0.1:8000 (Option 2 or 3 in run.bat)")

if __name__ == "__main__":
    test_webhook()
