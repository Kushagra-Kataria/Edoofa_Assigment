"""Google Sheets writer for persisting pipeline output."""

from __future__ import annotations

from typing import TYPE_CHECKING

import gspread

if TYPE_CHECKING:
    from file_scanner import VoiceNote
    from summarizer import SummaryResult

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

HEADERS: list[str] = [
    "Date",
    "Student Name",
    "Sender Type",
    "Seq #",
    "Transcript",
    "Summary",
    "Action Items",
    "Follow-Up",
    "Blockers",
]


# ---------------------------------------------------------------------------
# Connection
# ---------------------------------------------------------------------------

def connect_to_sheets(credentials_path: str, sheet_name: str) -> gspread.Worksheet:
    """Authenticate via service account and return the first worksheet.

    Creates the header row if the sheet is empty.

    Args:
        credentials_path: Path to a Google service-account JSON key file.
        sheet_name: Name of the Google Sheets spreadsheet to open.

    Returns:
        The active ``gspread.Worksheet``.
    """
    gc = gspread.service_account(filename=credentials_path)
    sh = gc.open(sheet_name)
    worksheet = sh.sheet1
    setup_headers(worksheet)
    return worksheet


# ---------------------------------------------------------------------------
# Header management
# ---------------------------------------------------------------------------

def setup_headers(worksheet: gspread.Worksheet) -> None:
    """Write header row with formatting if the sheet is empty."""
    first_row = worksheet.row_values(1)
    if first_row:
        return  # headers already present

    worksheet.append_row(HEADERS, value_input_option="USER_ENTERED")

    # Bold text + light-green background on the header row
    worksheet.format("1:1", {
        "textFormat": {"bold": True},
        "backgroundColor": {"red": 0.85, "green": 0.93, "blue": 0.83},
    })

    # Freeze the header row so it stays visible while scrolling
    worksheet.freeze(rows=1)


# ---------------------------------------------------------------------------
# Duplicate detection
# ---------------------------------------------------------------------------

def is_duplicate(
    worksheet: gspread.Worksheet,
    student_name: str,
    date: str,
    sequence: int,
) -> bool:
    """Return ``True`` if a row with the same student, date and sequence exists."""
    try:
        records = worksheet.get_all_records()
    except Exception:  # noqa: BLE001
        return False

    for record in records:
        rec_seq = record.get("Seq #")
        try:
            parsed_seq = int(rec_seq)
        except (ValueError, TypeError):
            parsed_seq = -1

        if (
            record.get("Student Name") == student_name
            and str(record.get("Date")) == date
            and parsed_seq == sequence
        ):
            return True
    return False


# ---------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------

def append_voice_note(
    worksheet: gspread.Worksheet,
    voice_note: "VoiceNote",
    transcript: str,
    summary_result: "SummaryResult",
) -> None:
    """Append a single processed voice note as a new row.

    Args:
        worksheet: Target Google Sheets worksheet.
        voice_note: Metadata about the audio file.
        transcript: The transcription text.
        summary_result: Parsed summary output from Gemini.
    """
    sender = summary_result.inferred_sender or voice_note.sender_type

    row: list[str] = [
        voice_note.date,
        voice_note.student_name,
        sender,
        str(voice_note.sequence),
        transcript,
        summary_result.summary,
        summary_result.action_items,
        summary_result.follow_ups,
        summary_result.blockers,
    ]

    worksheet.append_row(row, value_input_option="USER_ENTERED")
