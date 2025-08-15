import assemblyai as aai
from config import settings
from typing import Optional

# --- Service Initialization ---

# Configure the AssemblyAI SDK with the API key from our settings.
# This is done once when the module is imported.
try:
    aai.settings.api_key = settings.ASSEMBLYAI_API_KEY
    transcriber = aai.Transcriber()
except Exception as e:
    # If the API key is not set, the transcriber will not be available.
    # The application can handle this gracefully by checking if 'transcriber' is None.
    print(f"⚠️ AssemblyAI API key not configured. Transcription service will be unavailable. Error: {e}")
    transcriber = None

# --- Main Service Function ---

def transcribe_audio(audio_data: bytes) -> Optional[str]:
    """
    Transcribes the given audio data using the AssemblyAI service.

    Args:
        audio_data: The raw byte data of the audio file to be transcribed.

    Returns:
        The transcribed text as a string if successful, otherwise None.
        Returns None if the transcription service is not available, if the
        transcription fails, or if the resulting text is empty.
    """
    if not transcriber:
        print("❌ Cannot transcribe audio: AssemblyAI service is not initialized.")
        return None

    try:
        # Use the AssemblyAI SDK to transcribe the audio data
        transcript = transcriber.transcribe(audio_data)

        # Check for transcription errors
        if transcript.status == aai.TranscriptStatus.error:
            print(f"❌ AssemblyAI transcription failed: {transcript.error}")
            return None

        # Return the transcribed text, or None if it's empty
        return transcript.text if transcript.text else None

    except Exception as e:
        print(f"❌ An unexpected error occurred during transcription: {e}")
        return None

