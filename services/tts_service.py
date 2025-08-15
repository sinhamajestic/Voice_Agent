import requests
import json
from textwrap import wrap
import re
from typing import Optional

from config import settings

def generate_audio_from_text(text: str, is_error_message: bool = False) -> Optional[str]:
    """
    Generates audio from the given text using the Murf AI TTS API.

    This function handles text cleaning, chunking to respect API limits,
    and making the actual API request.

    Args:
        text: The input text to be converted to speech.
        is_error_message: A flag to indicate if a specific voice/style should be
                          used for delivering error messages.

    Returns:
        The URL of the generated audio file as a string, or None if an
        error occurs or the service is not properly configured.
    """
    if not settings.MURF_API_KEY:
        print("❌ Cannot generate audio: MURF_API_KEY is not set.")
        return None

    try:
        # 1. Clean and prepare the text for TTS processing.
        # Removes markdown-like syntax that shouldn't be spoken.
        final_text_for_tts = re.sub(r'^\d+\.\s*', '', text, flags=re.MULTILINE).replace('\n', ' ').strip()
        
        # 2. Truncate the text to the first chunk to avoid exceeding API limits.
        # Murf's API has a character limit, so we only send the first part.
        first_chunk = wrap(final_text_for_tts, 2500, break_long_words=False, replace_whitespace=False)[0]

        # 3. Prepare the request headers and payload.
        headers = {
            "api-key": settings.MURF_API_KEY,
            "Content-Type": "application/json; charset=utf-8"
        }
        
        payload = {
            "text": first_chunk,
            "voiceId": settings.DEFAULT_VOICE_ID  # Use the default voice from config
        }

        # 4. Make the POST request to the Murf AI API.
        response = requests.post(settings.MURF_TTS_URL, headers=headers, data=json.dumps(payload).encode('utf-8'), timeout=60)
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

        # 5. Parse the response and extract the audio URL.
        murf_data = response.json()
        audio_url = murf_data.get("audioFile") or murf_data.get("audio_url")

        if not audio_url:
            print("❌ Murf API response did not contain an audio URL.")
            return None

        return audio_url

    except requests.exceptions.RequestException as e:
        print(f"❌ Murf API request failed: {e}")
        return None
    except Exception as e:
        print(f"❌ An unexpected error occurred during TTS generation: {e}")
        return None

