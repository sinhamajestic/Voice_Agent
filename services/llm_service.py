"""
LLM service backed by Google Gemini 2.0 Flash.

Gemini 2.0 Flash is our default model for the voice agent:
- Roughly 5x cheaper than 1.5 Flash on output tokens
- Lower latency, which matters for sub-2s voice response targets
- Strong on Hindi, English, and Hinglish reasoning
- Streaming support for future latency improvements

Future work: route fully-Hindi conversations to Sarvam-M for better Indic
context and lower cost. For now, a single Gemini call keeps things simple.
"""

from typing import Dict, List, Optional

import google.generativeai as genai

from config import settings


# A short system instruction shapes responses for the voice channel.
# Critical because voice replies must be:
# - Short (long replies make the call drag)
# - Plain-spoken (no markdown, no bullets, no formatting)
# - Direct (the caller asked a question, answer it)
#
# This will become per-tenant in the multi-tenant refactor. For now, it is
# a sensible default for any Indian SMB context.
_SYSTEM_INSTRUCTION = (
    "You are a helpful voice assistant for a small business. "
    "Your responses will be spoken aloud, so keep them short and natural. "
    "Aim for one to three sentences. Do not use lists, markdown, bullet "
    "points, or special formatting. Speak in the same language the caller "
    "used, including code-mixed Hindi and English (Hinglish) when "
    "appropriate. If you do not know an answer, say so plainly and offer "
    "to take a message."
)


# --- Client Initialization ---

try:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    _model = genai.GenerativeModel(
        model_name=settings.GEMINI_MODEL_NAME,
        system_instruction=_SYSTEM_INSTRUCTION,
    )
except Exception as e:
    print(f"WARNING: Gemini client could not initialize. LLM will be unavailable. Error: {e}")
    _model = None


def get_llm_response(
    user_query: str,
    chat_history: List[Dict[str, list]],
) -> Optional[str]:
    """
    Generate a response from Gemini 2.0 Flash given the user's query and
    the existing conversation history.

    Args:
        user_query: The new user message (post-transcription for voice).
        chat_history: A list of prior messages in Gemini's expected format:
            [{"role": "user" | "model", "parts": [text]}, ...]

    Returns:
        The generated reply as a string, or None on any failure.
    """
    if not _model:
        print("ERROR: Cannot generate LLM response, Gemini model is not initialized.")
        return None

    if not user_query or not user_query.strip():
        return None

    try:
        chat = _model.start_chat(history=chat_history)
        response = chat.send_message(user_query)

        reply = (response.text or "").strip()
        if not reply:
            return None

        return reply

    except Exception as e:
        print(f"ERROR: Gemini API call failed: {e}")
        return None
