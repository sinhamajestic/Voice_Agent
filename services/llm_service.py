import google.generativeai as genai
from config import settings
from typing import List, Dict, Optional

# --- Service Initialization ---

# Configure the Google Gemini SDK with the API key from our settings.
try:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel(settings.GEMINI_MODEL_NAME)
except Exception as e:
    # Handle cases where the API key might be missing or invalid.
    print(f"⚠️ Google Gemini API key not configured. LLM service will be unavailable. Error: {e}")
    gemini_model = None

# --- Main Service Function ---

def get_llm_response(user_query: str, chat_history: List[Dict[str, any]]) -> Optional[str]:
    """
    Generates a response from the Google Gemini LLM based on the user's query
    and the existing conversation history.

    Args:
        user_query: The new query from the user.
        chat_history: A list of previous messages in the conversation,
                      following the format required by the Gemini API.

    Returns:
        The text of the LLM's response as a string, or None if an error occurs
        or the service is not initialized.
    """
    if not gemini_model:
        print("❌ Cannot generate LLM response: Gemini service is not initialized.")
        return None

    try:
        # Start a new chat session with the provided history
        chat = gemini_model.start_chat(history=chat_history)
        
        # Send the new user query to the model
        response = chat.send_message(user_query)

        # Return the generated text
        return response.text

    except Exception as e:
        print(f"❌ An unexpected error occurred while communicating with the Gemini API: {e}")
        return None

