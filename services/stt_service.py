"""
Speech-to-Text service backed by Sarvam Saaras v3.

Saaras v3 is Sarvam's current multi-mode STT model. It replaces both the
previous AssemblyAI integration and Sarvam's older Saarika v2.5 (which
the docs flag for upcoming deprecation).

What it does well for our use case:
- Native handling of Hindi, Hinglish, and 22+ Indian languages
- Telephony-optimized (8 kHz audio handling for the future Pro tier)
- Automatic language detection when language_code="unknown"
- Five output modes via the mode parameter:
    transcribe  - text in the spoken language (default, what we use)
    translate   - translate Indic speech to English
    verbatim    - exact word-for-word, no normalization
    translit    - phonetic Latin script
    codemix     - preserves code-mixed output as spoken
- INR billing through an Indian provider
"""

from io import BytesIO
from typing import Optional

from sarvamai import SarvamAI

from config import settings


# --- Client Initialization ---

try:
    _client = SarvamAI(api_subscription_key=settings.SARVAM_API_KEY)
except Exception as e:
    # If the key is missing or malformed at import time, we log it but allow
    # the app to start. Calls to transcribe_audio will fail loudly later.
    print(f"WARNING: Sarvam client could not initialize. STT will be unavailable. Error: {e}")
    _client = None


def transcribe_audio(audio_data: bytes, filename: str = "recording.webm") -> Optional[str]:
    """
    Transcribe raw audio bytes using Sarvam Saaras v3.

    Args:
        audio_data: Raw audio bytes received from the upload (any common
            container; Sarvam accepts wav, mp3, webm, m4a).
        filename: Hint filename so the SDK can infer the media type. The
            extension matters more than the basename.

    Returns:
        The transcribed text in the spoken language, or None on any failure.
        None is a signal to the caller to play the transcription error
        message, not a hard error.
    """
    if not _client:
        print("ERROR: Cannot transcribe, Sarvam client is not initialized.")
        return None

    if not audio_data or len(audio_data) < 100:
        # Too short to be real speech. Skip the API call.
        return None

    try:
        # The Sarvam SDK accepts a file-like object. Wrap bytes in BytesIO
        # and set a name so the SDK can detect the format from extension.
        audio_buffer = BytesIO(audio_data)
        audio_buffer.name = filename

        response = _client.speech_to_text.transcribe(
            file=audio_buffer,
            model=settings.STT_MODEL_NAME,
            language_code=settings.STT_LANGUAGE_CODE,
            # mode is only valid with saaras:v3; selects output flavor.
            # "transcribe" returns text in the spoken language.
            mode=settings.STT_MODE,
        )

        # Saaras returns a transcript field. Treat empty as no-speech.
        transcript = getattr(response, "transcript", None) or ""
        transcript = transcript.strip()

        if not transcript:
            return None

        return transcript

    except Exception as e:
        # Any transport, auth, or parsing failure ends up here. We log and
        # let the caller fall back to the user-friendly error message.
        print(f"ERROR: Sarvam Saaras transcription failed: {e}")
        return None
