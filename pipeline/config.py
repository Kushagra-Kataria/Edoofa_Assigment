"""Configuration loader for the Edoofa Voice Note Pipeline."""

import os
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project root (one level above pipeline/)
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")


@dataclass
class Config:
    """Pipeline configuration populated from environment variables."""

    GEMINI_API_KEY: str
    GOOGLE_SHEETS_NAME: str = "Edoofa Voice Notes"
    CREDENTIALS_PATH: str = str(Path(__file__).resolve().parent.parent / "credentials" / "service_account.json")
    VOICE_NOTES_DIR: str = str(Path(__file__).resolve().parent.parent / "voice_notes")

    def validate(self) -> None:
        """Ensure all required keys are present; raise clear errors if not."""
        missing: list[str] = []
        if not self.GEMINI_API_KEY:
            missing.append("GEMINI_API_KEY")
        if missing:
            raise EnvironmentError(
                f"Missing required environment variable(s): {', '.join(missing)}. "
                "Please set them in your .env file."
            )
        if not Path(self.CREDENTIALS_PATH).exists():
            print(f"⚠️  Warning: Google credentials not found at {self.CREDENTIALS_PATH}", file=sys.stderr)


def load_config(strict: bool = True) -> Config:
    """Create, validate, and return a Config instance."""
    cfg = Config(
        GEMINI_API_KEY=os.getenv("GEMINI_API_KEY", ""),
        GOOGLE_SHEETS_NAME=os.getenv("GOOGLE_SHEETS_NAME", "Edoofa Voice Notes"),
        CREDENTIALS_PATH=os.getenv(
            "CREDENTIALS_PATH",
            str(Path(__file__).resolve().parent.parent / "credentials" / "service_account.json"),
        ),
        VOICE_NOTES_DIR=os.getenv(
            "VOICE_NOTES_DIR",
            str(Path(__file__).resolve().parent.parent / "voice_notes"),
        ),
    )
    if strict:
        cfg.validate()
    return cfg

