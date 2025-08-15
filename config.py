import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load environment variables from a .env file at the project root
load_dotenv()

class Settings(BaseSettings):
    """
    Manages all application settings and API keys using Pydantic.
    It automatically reads from environment variables and a .env file.
    """
    # --- API Keys ---
    # It's crucial to have these set in your .env file for the app to work.
    MURF_API_KEY: str
    ASSEMBLYAI_API_KEY: str
    GEMINI_API_KEY: str

    # --- External Service URLs ---
    # Central location for API endpoints.
    MURF_TTS_URL: str = "https://api.murf.ai/v1/speech/generate"

    # --- Application Constants ---
    # Default voice ID and fallback messages for error handling.
    DEFAULT_VOICE_ID: str = "en-US-Terrell"
    FALLBACK_MESSAGE: str = "I'm having some trouble connecting right now. Please try again."
    TRANSCRIPTION_ERROR_MESSAGE: str = "Please be a little louder or speak clearly, I wasn't able to get anything."
    
    # --- LLM Configuration ---
    GEMINI_MODEL_NAME: str = 'gemini-1.5-flash-latest'

    class Config:
        """
        Pydantic configuration to specify the .env file location.
        """
        env_file = ".env"
        env_file_encoding = 'utf-8'

# Create a single, importable instance of the settings
settings = Settings()
