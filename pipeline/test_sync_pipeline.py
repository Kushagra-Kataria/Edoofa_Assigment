import base64
import time
import os
from main import audio_pipeline

DUMMY_OGG_B64 = (
    "T2dnUwACAAAAAAAAAAAoIQAAAAAAAAB2d3R5AAAAAABvcHVzAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
)

def test_sync():
    print("Testing LangGraph pipeline synchronously...")
    initial_state = {
        "audio_b64": DUMMY_OGG_B64,
        "group_name": "Edoofa - Mock Student",
        "sender_id": "233501234567@c.us",
        "timestamp": int(time.time()),
        "duration": 15,
        "transcript": "",
        "error": ""
    }
    
    result = audio_pipeline.invoke(initial_state)
    print("\n--- PIPELINE EXECUTION COMPLETED ---")
    print(f"Transcript: {result.get('transcript')}")
    print(f"Error: {result.get('error')}")
    if result.get('analysis'):
        print(f"Analysis summary: {result['analysis'].summary}")
        print(f"Analysis action items: {result['analysis'].action_items}")
        print(f"Analysis follow-up required: {result['analysis'].follow_up_required}")

if __name__ == "__main__":
    test_sync()
