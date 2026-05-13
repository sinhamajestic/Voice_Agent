"""
Text-to-Speech service backed by Sarvam Bulbul v3.

Bulbul v3 is Sarvam's flagship neural TTS (released Feb 2026) with 39
Indian voice personas across Hindi, English, Hinglish, and 8 other Indic
languages. It replaces the previous Murf integration.

Why Bulbul v3 over Murf:
- Voices sound natively Indian, not translated American
- Handles code-mixed (Hinglish) text gracefully via built-in preprocessing
- Telephony-optimized at 8kHz for the future Pro tier
- Cheaper per character
- Same vendor as Saaras STT, so one key, one bill, one INR invoice

Notes on v3 vs v2:
- v2 speakers (anushka, manisha, vidya, arya, abhilash, karun, hitesh) are
  NOT available in v3. Speaker catalogs are not interchangeable.
- v3 drops pitch and loudness parameters (silently ignored if passed).
- v3 adds temperature for prosody variation control.
- v3 max input: 2500 chars (was 1500 in v2).
"""

import base64
import re
from textwrap import wrap
from typing import Optional

from sarvamai import SarvamAI

from config import settings


# --- Client Initialization ---

try:
    _client = SarvamAI(api_subscription_key=settings.SARVAM_API_KEY)
except Exception as e:
    print(f"WARNING: Sarvam client could not initialize. TTS will be unavailable. Error: {e}")
    _client = None


def _clean_text_for_tts(text: str) -> str:
    """
    Strip markdown-like syntax that should not be spoken.

    Removes numbered list prefixes ("1. ", "2. "), bullet markers, and
    collapses newlines so the TTS does not pause oddly mid-sentence.
    """
    cleaned = re.sub(r"^\s*\d+\.\s*", "", text, flags=re.MULTILINE)
    cleaned = re.sub(r"^\s*[-*]\s*", "", cleaned, flags=re.MULTILINE)
    cleaned = cleaned.replace("\n", " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def generate_audio_from_text(
    text: str,
    is_error_message: bool = False,
) -> Optional[str]:
    """
    Convert text to a base64-encoded audio data URL playable in the browser.

    Sarvam returns audio as base64-encoded WAV. We wrap it in a data URL so
    the frontend can play it directly via the <audio> element's src, with
    no separate file hosting needed. This is simpler than the old Murf flow
    which returned an external URL.

    Args:
        text: The text to synthesize.
        is_error_message: Reserved for future use (different voice or pace
            for errors). Currently uses the same voice for consistency.

    Returns:
        A data URL string like "data:audio/wav;base64,..." that the frontend
        can assign directly to an <audio> element's src. Returns None on
        failure.
    """
    if not _client:
        print("ERROR: Cannot generate audio, Sarvam client is not initialized.")
        return None

    if not text or not text.strip():
        return None

    try:
        cleaned = _clean_text_for_tts(text)

        # Truncate to first chunk if too long. Long-response chunking with
        # audio concatenation is a future improvement; for the demo and
        # design-partner phase, first-chunk-only keeps the system simple
        # and keeps latency predictable.
        chunks = wrap(
            cleaned,
            settings.TTS_MAX_CHARS,
            break_long_words=False,
            replace_whitespace=False,
        )
        first_chunk = chunks[0] if chunks else cleaned

        response = _client.text_to_speech.convert(
            text=first_chunk,
            model=settings.TTS_MODEL_NAME,
            speaker=settings.TTS_SPEAKER,
            target_language_code=settings.TTS_TARGET_LANGUAGE_CODE,
            pace=settings.TTS_PACE,
            # temperature is v3-specific; controls prosody variation.
            temperature=settings.TTS_TEMPERATURE,
        )

        # Sarvam returns audio chunks as a list of base64-encoded strings.
        # Concatenate them into a single base64 string for the data URL.
        audio_chunks = getattr(response, "audios", None) or []
        if not audio_chunks:
            print("ERROR: Sarvam Bulbul response contained no audio data.")
            return None

        # Each chunk is already a base64 WAV. Decode, concatenate raw bytes,
        # re-encode. This is the safe path; concatenating base64 strings
        # directly can produce invalid output when chunk lengths are not
        # multiples of 3 bytes.
        raw_audio = b"".join(base64.b64decode(chunk) for chunk in audio_chunks)
        encoded = base64.b64encode(raw_audio).decode("ascii")

        return f"data:audio/wav;base64,{encoded}"

    except Exception as e:
        print(f"ERROR: Sarvam Bulbul TTS failed: {e}")
        return None
