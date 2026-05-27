import os
import base64
from typing import TypedDict
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime
import requests

# LangChain & LangGraph Imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv
import gspread # Add this
import ast
load_dotenv()
app = FastAPI(title="Edoofa Voice Note Processor (Agentic)")


# ==========================================
# PYDANTIC MODELS
# ==========================================

class WebhookPayload(BaseModel):
    groupId: str
    groupName: str
    senderId: str
    timestamp: int
    duration: int
    audioBase64: str


class VoiceNoteAnalysis(BaseModel):
    summary: str = Field(description="A concise summary of the voice note.")
    action_items: list[str] = Field(description="List of tasks or follow-ups. Empty list if none.")
    follow_up_required: bool = Field(description="True if tasks or blockers require follow-up, otherwise False.")

# ==========================================
# LANGGRAPH STATE & NODES
# ==========================================

# Define the state that will be passed between nodes
class GraphState(TypedDict):
    audio_b64: str
    group_name: str
    sender_id: str
    timestamp: int
    duration: int
    transcript: str
    analysis: VoiceNoteAnalysis
    error: str


def transcribe_audio_node(state: GraphState):
    """Node 1: Passes the raw audio to Gemini to extract a clean transcript."""
    print(f"🎙️ Extracting transcript for {state['group_name']}...")
    try:
        llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0.2)

        # Gemini supports native base64 multimodal files
        message = HumanMessage(
            content=[
                {"type": "text", "text": "Please transcribe this audio exactly as spoken. Do not summarize yet."},
                {
                    "type": "file",
                    "source_type": "base64",
                    "mime_type": "audio/ogg",
                    "data": state['audio_b64']
                }
            ]
        )

        response = llm.invoke([message])
        return {"transcript": response.content}
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        return {"error": str(e), "transcript": "FAILED"}


def analyze_transcript_node(state: GraphState):
    """Node 2: Takes the transcript and forces structured JSON output."""
    if state.get("error"):
        return state  # Skip if transcription failed

    print("🧠 Analyzing transcript with structured output...")
    try:
        # Use with_structured_output to enforce our Pydantic schema
        llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0)
        structured_llm = llm.with_structured_output(VoiceNoteAnalysis)

        prompt = (
            f"Analyze the following student update and extract the required fields.\n\n"
            f"Transcript: {state['transcript']}"
        )

        analysis = structured_llm.invoke(prompt)
        return {"analysis": analysis}
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return {"error": str(e)}


def push_to_sheets_node(state: GraphState):
    if state.get("error"):
        print("Skipping Sheets push due to earlier error.")
        return state

    print("[SHEET] Preparing Google Sheets update payload...")
    
    # Format Date to DD-MM-YY
    date_str = datetime.fromtimestamp(state['timestamp']).strftime('%d-%m-%y')
    sender_role = "Mentor" if "YOUR_TEAM_NUMBER" in state['sender_id'] else "Student"

    # --- 1. CLEAN THE TRANSCRIPT ---
    raw_transcript = state['transcript']
    clean_transcript = str(raw_transcript)  # Fallback

    try:
        # Step A: Safely parse the string back into a Python list
        if isinstance(raw_transcript, str) and raw_transcript.strip().startswith("["):
            parsed_data = ast.literal_eval(raw_transcript)
        else:
            parsed_data = raw_transcript

        # Step B: If it's a list, loop through and extract ONLY the 'text' keys
        if isinstance(parsed_data, list):
            text_blocks = [item['text'] for item in parsed_data if isinstance(item, dict) and 'text' in item]
            clean_transcript = " ".join(text_blocks).strip()

    except Exception as e:
        print(f"[SHEET] Warning: Could not parse transcript cleanly, falling back to raw string. Error: {e}")

    # Format elements
    action_items_str = ", ".join(state['analysis'].action_items) if state['analysis'].action_items else "None"
    follow_up_str = "Yes" if state['analysis'].follow_up_required else "No"
    duration_str = f"{state['duration']} sec"

    payload = {
        "date": date_str,
        "student": state['group_name'],
        "sender": state['sender_id'],
        "role": sender_role,
        "duration": duration_str,
        "transcript": clean_transcript,
        "summary": state['analysis'].summary,
        "action_items": action_items_str,
        "follow_up_required": follow_up_str
    }

    SHEETS_WEBHOOK_URL = "https://script.google.com/macros/s/AKfycbx3nWKiLmWyrYaidvFAB955FZTAdT7tJV0Uj3pZhxqXgeN8yfZb5xj6xtFc79Io1g-6DA/exec"
    try:
        print(f"[SHEET] Posting voice note details to Apps Script for {state['group_name']}...")
        response = requests.post(SHEETS_WEBHOOK_URL, json=payload, timeout=15)
        print(f"[SHEET] Post completed successfully! Status code: {response.status_code}")
    except Exception as e:
        print(f"[SHEET] POST request failed: {e}")
        state['error'] = str(e)
    return state
# ==========================================
# BUILD THE GRAPH
# ==========================================

workflow = StateGraph(GraphState)

workflow.add_node("transcribe", transcribe_audio_node)
workflow.add_node("analyze", analyze_transcript_node)
workflow.add_node("save", push_to_sheets_node)

workflow.set_entry_point("transcribe")
workflow.add_edge("transcribe", "analyze")
workflow.add_edge("analyze", "save")
workflow.add_edge("save", END)

# Compile the LangGraph application
audio_pipeline = workflow.compile()


# ==========================================
# API ENDPOINT
# ==========================================

def run_pipeline(payload: WebhookPayload):
    initial_state = {
        "audio_b64": payload.audioBase64,
        "group_name": payload.groupName,
        "sender_id": payload.senderId,
        "timestamp": payload.timestamp,
        "duration": payload.duration, # <-- Added
        "transcript": "",
        "error": ""
    }
    audio_pipeline.invoke(initial_state)

@app.post("/webhook/voice-note")
async def receive_voice_note(payload: WebhookPayload, background_tasks: BackgroundTasks):
    print(f"📥 Webhook received from {payload.groupName}. Routing to LangGraph...")
    background_tasks.add_task(run_pipeline, payload)
    return {"status": "success", "message": "Pipeline triggered"}




if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
