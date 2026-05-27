"""AI summarisation of voice-note transcripts via Google Gemini."""

import time
from dataclasses import dataclass

from google import genai


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class SummaryResult:
    """Structured output from the Gemini summariser."""

    summary: str
    action_items: str
    follow_ups: str
    blockers: str
    inferred_sender: str


# ---------------------------------------------------------------------------
# Prompt template
# ---------------------------------------------------------------------------

SUMMARY_PROMPT = """\
You are an assistant for Edoofa, an education consultancy that helps students study abroad.
Analyze this voice note transcript from a WhatsApp group for student "{student_name}".
The voice note was sent by: {sender_type}.

TRANSCRIPT:
{transcript}

Extract the following. Be concise and actionable:

SUMMARY: (2-3 sentences summarizing the key points)

ACTION ITEMS: (Bulleted list of specific tasks. Write "None" if none.)

FOLLOW-UP: (What follow-up is needed and by when. Write "None" if none.)

BLOCKERS: (Any issues or blockers mentioned. Write "None" if none.)
"""

_SENDER_SUFFIX = (
    "\nSENDER TYPE: (Based on the content, is this from a Student, Parent, or Edoofa Mentor?)"
)


# ---------------------------------------------------------------------------
# Retry helper
# ---------------------------------------------------------------------------

_MAX_RETRIES: int = 3
_BACKOFF_SECONDS: tuple[int, ...] = (2, 4, 8)


def _with_retry(fn, *args, **kwargs):
    """Call *fn* up to ``_MAX_RETRIES`` times with exponential back-off."""
    last_err: Exception | None = None
    for attempt in range(_MAX_RETRIES):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            if attempt < _MAX_RETRIES - 1:
                time.sleep(_BACKOFF_SECONDS[attempt])
    return last_err


# ---------------------------------------------------------------------------
# Response parser
# ---------------------------------------------------------------------------

def _parse_response(text: str) -> dict[str, str]:
    """Split a Gemini response into labelled sections.

    Looks for headings like ``SUMMARY:``, ``ACTION ITEMS:``, etc. and
    returns the text following each heading up to the next heading (or end
    of string).
    """
    sections: dict[str, str] = {
        "summary": "",
        "action_items": "",
        "follow_ups": "",
        "blockers": "",
        "inferred_sender": "",
    }

    markers: list[tuple[str, str]] = [
        ("SUMMARY:", "summary"),
        ("ACTION ITEMS:", "action_items"),
        ("FOLLOW-UP:", "follow_ups"),
        ("BLOCKERS:", "blockers"),
        ("SENDER TYPE:", "inferred_sender"),
    ]

    upper_text = text.upper()
    # Find positions of each marker
    positions: list[tuple[int, str]] = []
    for marker, key in markers:
        idx = upper_text.find(marker.upper())
        if idx != -1:
            positions.append((idx + len(marker), key))

    # Sort by position so we can slice between markers
    positions.sort(key=lambda p: p[0])

    for i, (start, key) in enumerate(positions):
        end = positions[i + 1][0] - len(markers[i + 1][0]) if i + 1 < len(positions) else len(text)
        # Find end more accurately
        if i + 1 < len(positions):
            # Search backwards from the next marker start for the marker label
            next_marker_label = [m for m, k in markers if k == positions[i + 1][1]][0]
            end = upper_text.find(next_marker_label.upper(), start)
        sections[key] = text[start:end].strip()

    return sections


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def summarize(
    transcript: str,
    student_name: str,
    sender_type: str,
    api_key: str,
) -> SummaryResult:
    """Generate a structured summary of a voice-note transcript.

    Args:
        transcript: The plain-text transcript to summarise.
        student_name: Name of the student the note belongs to.
        sender_type: Who sent the note (Student / Parent / Edoofa Mentor / Unknown).
        api_key: Google Gemini API key.

    Returns:
        A ``SummaryResult`` with the parsed sections.
    """
    client = genai.Client(api_key=api_key)

    prompt = SUMMARY_PROMPT.format(
        student_name=student_name,
        sender_type=sender_type,
        transcript=transcript,
    )
    if sender_type == "Unknown":
        prompt += _SENDER_SUFFIX

    def _call() -> str:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
        )
        return response.text

    result = _with_retry(_call)

    if isinstance(result, Exception):
        return SummaryResult(
            summary=f"[SUMMARIZATION FAILED: {result}]",
            action_items="",
            follow_ups="",
            blockers="",
            inferred_sender="",
        )

    parsed = _parse_response(result)
    return SummaryResult(
        summary=parsed["summary"],
        action_items=parsed["action_items"],
        follow_ups=parsed["follow_ups"],
        blockers=parsed["blockers"],
        inferred_sender=parsed["inferred_sender"],
    )
