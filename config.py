from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load environment variables from a .env file at the project root
load_dotenv()


class Settings(BaseSettings):
    """
    Centralized configuration for the voice agent.

    All API keys, model names, and service defaults live here. Pydantic
    BaseSettings reads from environment variables and the .env file.
    """

    # --- API Keys ---
    # Sarvam covers both speech-to-text (Saaras v3) and text-to-speech (Bulbul).
    # Gemini covers the LLM. Two vendors total, both India-friendly.
    SARVAM_API_KEY: str
    GEMINI_API_KEY: str

    # --- LLM Configuration ---
    # Gemini 2.0 Flash: cheaper than 1.5, faster, and competitive on quality.
    GEMINI_MODEL_NAME: str = "gemini-2.0-flash"

    # --- STT Configuration ---
    # Saaras v3 is Sarvam's current multi-mode STT model and replaces the
    # deprecated Saarika v2.5. Modes: transcribe (default), translate,
    # verbatim, translit, codemix. "transcribe" returns plain text in the
    # spoken language with number and punctuation normalization.
    STT_MODEL_NAME: str = "saaras:v3"
    STT_MODE: str = "transcribe"
    # "unknown" enables automatic language detection. Saaras v3 handles
    # 22+ Indian languages plus English and code-mixed (Hinglish) speech.
    STT_LANGUAGE_CODE: str = "unknown"

    # --- TTS Configuration ---
    # Bulbul v3 is Sarvam's flagship TTS (released Feb 2026), with 39
    # voices, native code-mixing support, and explicit telephony tuning.
    # Note: v2 and v3 have DIFFERENT speaker catalogs and are not
    # interchangeable. v3 also drops pitch and loudness (those are v2-only).
    TTS_MODEL_NAME: str = "bulbul:v3"
    # "priya" is a warm, professional female voice in the v3 catalog,
    # well-suited to clinic / salon / service-business defaults.
    # Other v3 female options: neha, pooja, ritu, simran, kavya, shreya.
    # Default male v3 voice is "shubh". Swap per tenant later.
    TTS_SPEAKER: str = "priya"
    # Pace range in v3: 0.5 (slower) to 2.0 (faster). 1.0 is natural speed.
    TTS_PACE: float = 1.0
    # Temperature controls prosody variation (v3 only). 0.6 is the docs
    # default; lower = more deterministic, higher = more expressive.
    TTS_TEMPERATURE: float = 0.6
    # hi-IN is a sensible Indian SMB default. Override per tenant later.
    TTS_TARGET_LANGUAGE_CODE: str = "hi-IN"

    # --- Application Constants ---
    # User-facing fallback messages. These get sent through TTS, so write them
    # in the same tone as the agent itself.
    FALLBACK_MESSAGE: str = (
        "I am having some trouble right now. Please try again in a moment."
    )
    TRANSCRIPTION_ERROR_MESSAGE: str = (
        "Sorry, I could not catch that. Could you please say it again?"
    )

    # --- TTS Chunking ---
    # Bulbul v3 accepts up to 2500 chars per request. We still chunk to be
    # safe and to avoid synthesizing a paragraph when the caller only needs
    # a sentence. Future work: split long replies across multiple TTS calls
    # and concatenate.
    TTS_MAX_CHARS: int = 2500

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Single importable settings instance
settings = Settings()
