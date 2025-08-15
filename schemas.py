from pydantic import BaseModel
from typing import Optional

# --- Request Schemas ---

class TextQuery(BaseModel):
    """
    Defines the shape for a text-based query to the agent.
    This is used for the /agent/chat_text/{session_id} endpoint.
    """
    query: str


# --- Response Schemas ---

class ChatResponse(BaseModel):
    """
    Defines the structure for a successful response from the agent.
    It includes the audio URL for the agent's spoken response,
    the transcript of the user's query, and the full text from the LLM.
    """
    audio_url: str
    user_transcript: str
    llm_response: str


class ErrorResponse(BaseModel):
    """
    Defines the structure for an error response.
    This can be used for various failure scenarios, such as transcription
    failures or critical pipeline errors. The fields are optional to
    accommodate different error types.
    """
    detail: Optional[str] = None
    audio_url: Optional[str] = None
    text: Optional[str] = None
    is_error: bool = True

