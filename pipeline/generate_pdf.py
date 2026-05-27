import os
from fpdf import FPDF

class PremiumPDF(FPDF):
    def header(self):
        # Decorative top bar
        self.set_fill_color(0, 102, 204) # Deep Indigo Blue
        self.rect(0, 0, 210, 8, "F")
        
    def footer(self):
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Page {self.page_no()} | Edoofa Real-Time Voice Note Pipeline Brief", align="C")

def create_architecture_pdf():
    pdf = PremiumPDF()
    pdf.set_margins(18, 18, 18)
    pdf.add_page()
    
    # 1. Main Title
    pdf.set_font("helvetica", "B", 22)
    pdf.set_text_color(0, 51, 102) # Dark Navy
    pdf.cell(0, 12, "Edoofa Voice Note Pipeline", new_x="LMARGIN", new_y="NEXT")
    
    # Subtitle
    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "Real-Time Agentic Architecture, Workflow, and Approach", new_x="LMARGIN", new_y="NEXT")
    
    # Decorative line divider
    pdf.set_draw_color(0, 102, 204)
    pdf.set_line_width(0.8)
    pdf.line(18, 38, 192, 38)
    pdf.ln(8)
    
    # 2. Core Understanding
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 8, "1. Core Understanding", new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(40, 40, 40)
    understanding_text = (
        "Edoofa coordinates study-abroad programs for international students. Regular updates from "
        "students, parents, and mentors are shared in WhatsApp groups via audio voice notes. "
        "Historically, extracting actionable updates was a manual, slow process. "
        "This system fully automates this workflow: it captures voice notes in real-time, "
        "transcribes them with AI, agentically extracts summaries/actions/follow-up triggers, "
        "and immediately logs them in a structured Google Sheet."
    )
    pdf.multi_cell(0, 5.5, understanding_text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    
    # 3. System Architecture
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 8, "2. System Architecture", new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(40, 40, 40)
    architecture_text = (
        "The system is built on an event-driven, real-time webhook design divided into two local layers:\n"
        "  - Scraper Layer (Node.js): Listens to WhatsApp groups via whatsapp-web.js, captures audio "
        "media, converts it to base64 format, and forwards it instantly to the backend webhook.\n"
        "  - Agentic Layer (FastAPI & LangGraph): Stateful background executor that transcribes audio "
        "bytes using Gemini multimodal APIs, extracts key action items using Pydantic JSON schemas, "
        "and posts structured rows to a Google Apps Script Web App."
    )
    pdf.multi_cell(0, 5.5, architecture_text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    
    # 4. Data Flow
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 8, "3. Event-Driven Data Path", new_x="LMARGIN", new_y="NEXT")
    
    steps = [
        "1. Voice Note Sent: Audio message is delivered in a monitored WhatsApp group.",
        "2. Capture & Base64: Node listener downloads the media and converts it to base64.",
        "3. HTTP Webhook: Payload is posted to http://127.0.0.1:8000/webhook/voice-note.",
        "4. LangGraph Transcribe: Gemini Multimodal API transcribes base64 bytes directly.",
        "5. LangGraph Analyze: Gemini extracts summary, actions, and follow-ups as a Pydantic object.",
        "6. Google Apps Script POST: Final node POSTs payload to Google Apps Script Web App URL.",
        "7. Google Sheet Persist: Apps Script appends the row and auto-calculates daily sequence numbers."
    ]
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(40, 40, 40)
    for step in steps:
        pdf.cell(0, 5.5, f"-  {step}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    
    # 5. Engineering Approach & Best Practices
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 8, "4. Key Design Decisions", new_x="LMARGIN", new_y="NEXT")
    
    decisions = [
        "Apps Script Web App Method: Replaces heavy local gspread credentials with serverless Google Script hooks.",
        "Gemini Multimodal Processing: Native base64 audio processing eliminates external speech-to-text costs.",
        "Windows CP1252 Terminal Safety: Emojis-free logs prevent CP1252 encoding crashes.",
        "Recursive Git Exclusions: Secure recursive staging excludes all private credentials, venvs, and logs."
    ]
    for dec in decisions:
        pdf.cell(0, 5.5, f"-  {dec}", new_x="LMARGIN", new_y="NEXT")
        
    # Write PDF to root folder
    root_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_path = os.path.join(root_path, "Edoofa_System_Architecture.pdf")
    pdf.output(output_path)
    print(f"PDF generated successfully at: {output_path}")

if __name__ == "__main__":
    create_architecture_pdf()
