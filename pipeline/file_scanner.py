"""File scanner for discovering and tracking voice note audio files."""

import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class VoiceNote:
    """Represents a single voice note file with parsed metadata."""

    student_name: str
    sender_type: str
    date: str
    sequence: int
    file_path: Path


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

AUDIO_EXTENSIONS: set[str] = {".ogg", ".opus", ".mp3", ".wav", ".m4a"}

FILENAME_PATTERN: re.Pattern[str] = re.compile(
    r"^(\d{4}-\d{2}-\d{2})_(\d{2})_?(\w+)?\.\w+$"
)

_SENDER_MAP: dict[str, str] = {
    "student": "Student",
    "parent": "Parent",
    "edoofa_mentor": "Edoofa Mentor",
}

PROCESSED_FILE: Path = Path(__file__).parent / "processed.json"


# ---------------------------------------------------------------------------
# Directory scanning
# ---------------------------------------------------------------------------

def scan_directory(voice_notes_dir: str) -> list[VoiceNote]:
    """Walk *voice_notes_dir* and return a sorted list of VoiceNote objects.

    Each immediate subdirectory is treated as a student folder.  The folder
    name (underscores → spaces) becomes the student name.  Audio files are
    parsed against ``FILENAME_PATTERN``; unrecognised filenames fall back to
    the file's modification date and an auto-incremented sequence number.
    """
    root = Path(voice_notes_dir)
    if not root.exists():
        raise FileNotFoundError(f"Voice notes directory not found: {root}")

    notes: list[VoiceNote] = []

    for student_dir in sorted(root.iterdir()):
        if not student_dir.is_dir():
            continue

        student_name: str = student_dir.name.replace("_", " ")
        fallback_seq: int = 0

        for audio_file in sorted(student_dir.iterdir()):
            if not audio_file.is_file():
                continue
            if audio_file.suffix.lower() not in AUDIO_EXTENSIONS:
                continue

            match = FILENAME_PATTERN.match(audio_file.name)

            if match:
                date_str: str = match.group(1)
                sequence: int = int(match.group(2))
                raw_sender: str = match.group(3) or ""
                sender_type: str = _SENDER_MAP.get(raw_sender.lower(), "Unknown")
            else:
                # Fallback: use file modification timestamp
                mtime = audio_file.stat().st_mtime
                date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
                fallback_seq += 1
                sequence = fallback_seq
                sender_type = "Unknown"

            notes.append(
                VoiceNote(
                    student_name=student_name,
                    sender_type=sender_type,
                    date=date_str,
                    sequence=sequence,
                    file_path=audio_file,
                )
            )

    # Deterministic order: student → date → sequence
    notes.sort(key=lambda n: (n.student_name, n.date, n.sequence))
    return notes


# ---------------------------------------------------------------------------
# Processed-file tracking
# ---------------------------------------------------------------------------

def load_processed() -> set[str]:
    """Return the set of already-processed file-path strings."""
    if not PROCESSED_FILE.exists():
        return set()
    try:
        with PROCESSED_FILE.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
            return set(data) if isinstance(data, list) else set()
    except (json.JSONDecodeError, OSError):
        return set()


def mark_processed(file_path: Path) -> None:
    """Add *file_path* to the persistent processed set."""
    processed = load_processed()
    processed.add(str(file_path))
    with PROCESSED_FILE.open("w", encoding="utf-8") as fh:
        json.dump(sorted(processed), fh, indent=2)


def scan_new_files(voice_notes_dir: str) -> list[VoiceNote]:
    """Scan the directory and return only files that haven't been processed."""
    all_notes = scan_directory(voice_notes_dir)
    processed = load_processed()
    return [n for n in all_notes if str(n.file_path) not in processed]
