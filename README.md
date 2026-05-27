# Edoofa WhatsApp Voice Note Pipeline - Real-Time LangGraph

> Real-time event-driven WhatsApp voice note capture, transcribed and analyzed agentically using LangGraph and Google Gemini, with automated logging.

---

## 🏗️ Architecture

```
WhatsApp Group Voice Note
        ↓
Node.js Real-time Scraper (pipeline/index.js)   ← Captures & forwards media base64
        ↓
FastAPI Server webhook (pipeline/main.py)       ← Listens on port 8000
        ↓
LangGraph Agentic Pipeline
  ├── Gemini 2.0 / 1.5                  ← Multimodal Speech-to-Text (transcribe node)
  ├── Gemini 2.0 / 1.5                  ← Structured JSON Extractor (analyze node)
  └── push_to_sheets_node               ← Google Sheets / console persistence
```

---

## 📋 Prerequisites

| Tool | Version | Download |
|------|---------|----------|
| Node.js | 18+ | [nodejs.org](https://nodejs.org/) |
| Python | 3.9+ | [python.org](https://www.python.org/downloads/) |
| Google Chrome | Latest | [google.com/chrome](https://www.google.com/chrome/) |

### API Keys Needed

| Service | Purpose | Get It |
|---------|---------|--------|
| Google Gemini | Multimodal STT + Structured Analysis | [aistudio.google.com](https://aistudio.google.com/apikey) |
| Google Cloud | Sheets API (Optional) | [console.cloud.google.com](https://console.cloud.google.com/) |

---

## 🚀 Setup Guide

### Step 1: Clone / Download the Project

```bash
cd d:\Edoofa
```

### Step 2: Configure Environment

```bash
copy .env.example .env
```

Edit `.env` and fill in your Gemini key:

```env
GEMINI_API_KEY=your-gemini-key
GOOGLE_SHEETS_NAME=Edoofa Voice Notes
CREDENTIALS_PATH=./credentials/service_account.json
TARGET_GROUPS=Edoofa
```

### Step 3: Install Dependencies

```bash
# Node.js (Real-time WhatsApp Scraper)
cd pipeline
npm install

# Python (FastAPI + LangGraph Webhook)
venv\Scripts\activate
pip install -r requirements.txt
```

---

## ▶️ How to Use

### Option A: Interactive Launcher (Easiest)

Double-click the `run.bat` file in the root directory to access the launcher menu:

```
[1] Start WhatsApp Real-Time Listener (Node.js)  ← Scraper running in background
[2] Start FastAPI LangGraph Server (Python)     ← Backend webhook server
[3] Start Both Concurrently                     ← Launches server & listener in parallel
[4] Test Webhook Simulation (Mock Request)      ← Triggers a mock base64 audio request
[5] Exit
```

### Option B: Manual Commands

```bash
# Start FastAPI Webhook Server
cd pipeline
venv\Scripts\activate
python main.py

# Start WhatsApp Scraper Listener
cd pipeline
npm start
# -> Scan the QR code on first startup to authenticate!
```

---

## 🧪 Webhook Simulation Testing

We have included a mock webhook simulation tool so that you can verify the end-to-end LangGraph execution flow without requiring active WhatsApp group messages:

1. Start the FastAPI server (Option `2` in `run.bat` or `python main.py`).
2. Run the webhook simulation (Option `4` in `run.bat` or `python test_webhook.py`).
3. View the server console to observe the agentic transcription and structured JSON extraction stages!
