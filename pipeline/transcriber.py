"""Audio transcription via the Deepgram Nova-2 API with retry logic."""

import time
from pathlib import Path

from deepgram import DeepgramClient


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
    return last_err  # will be handled by the caller


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def transcribe(file_path: str, api_key: str) -> str:
    """Transcribe an audio file and return the plain-text transcript.

    Uses Deepgram Nova-2 with smart formatting, diarisation, and automatic
    language detection.  Retries up to three times on transient failures.

    Args:
        file_path: Absolute path to the audio file.
        api_key: Deepgram API key.

    Returns:
        The transcript string, or an error placeholder on final failure.
    """
    audio_path = Path(file_path)
    if not audio_path.exists():
        return f"[TRANSCRIPTION FAILED: file not found – {file_path}]"

    audio_bytes: bytes = audio_path.read_bytes()

    def _call() -> str:
        client = DeepgramClient(api_key)
        response = client.listen.v1.media.transcribe_file(
            request=audio_bytes,
            model="nova-2",
            smart_format=True,
            diarize=True,
            detect_language=True,
        )
        transcript: str = (
            response.results.channels[0].alternatives[0].transcript
        )
        return transcript.strip()

    result = _with_retry(_call)

    if isinstance(result, Exception):
        return f"[TRANSCRIPTION FAILED: {result}]"
    return result
