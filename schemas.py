from typing import Optional

from pydantic import BaseModel


# --- Request Schemas ---


class TextQuery(BaseModel):
    """
    Text-based query payload for /agent/chat_text/{session_id}.
    """

    query: str


# --- Response Schemas ---


class ChatResponse(BaseModel):
    """
    Successful agent response.

    audio_url is a base64 data URL of the form "data:audio/wav;base64,..."
    that the frontend can assign directly to an <audio> element's src. We
    keep the field name "audio_url" for frontend compatibility even though
    it is no longer an external URL.
    """

    audio_url: str
    user_transcript: str
    llm_response: str


class ErrorResponse(BaseModel):
    """
    Structured error response. All fields optional so this can carry
    either a plain-text detail or a synthesized error audio.
    """

    detail: Optional[str] = None
    audio_url: Optional[str] = None
    text: Optional[str] = None
    is_error: bool = True
