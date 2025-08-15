import sys
import os

# --- Force UTF-8 encoding ---
# This is a good practice to ensure cross-platform compatibility.
os.environ['PYTHONIOENCODING'] = 'utf-8'
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from fastapi import FastAPI, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

# --- Local Imports ---
# Import our refactored modules: settings, schemas, and services.
from config import settings
from schemas import TextQuery, ChatResponse, ErrorResponse
from services.stt_service import transcribe_audio
from services.llm_service import get_llm_response
from services.tts_service import generate_audio_from_text

# --- In-Memory Datastore for Chat History ---
# A simple dictionary to store conversation history for each session.
chat_histories = {}

# --- FastAPI App Initialization ---
app = FastAPI(title="AI Voice Agent API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- Helper Functions ---
async def generate_error_audio_response(message: str = settings.FALLBACK_MESSAGE) -> JSONResponse:
    """Generates a generic fallback audio response for critical errors."""
    audio_url = generate_audio_from_text(message, is_error_message=True)
    if audio_url:
        return JSONResponse(
            status_code=500,
            content={"audio_url": audio_url, "text": message, "is_error": True}
        )
    # This is a critical failure if we can't even generate the error audio.
    return JSONResponse(
        status_code=500,
        content={"detail": "A critical error occurred and a fallback response could not be generated."}
    )

# --- Main Application Logic ---
async def unified_chat_logic(session_id: str, user_query: str) -> JSONResponse:
    """
    Handles the core logic: LLM interaction, history management, and TTS generation.
    This function is now cleaner as it delegates tasks to the respective services.
    """
    if not user_query or not user_query.strip():
        return JSONResponse(status_code=400, content={"detail": "Query cannot be empty."})

    # 1. Initialize or retrieve chat history
    if session_id not in chat_histories:
        chat_histories[session_id] = []
    
    # 2. Get response from the LLM service
    llm_response_text = get_llm_response(user_query, chat_histories[session_id])
    if not llm_response_text:
        return await generate_error_audio_response()

    # 3. Update chat history
    chat_histories[session_id].append({"role": "user", "parts": [user_query]})
    chat_histories[session_id].append({"role": "model", "parts": [llm_response_text]})

    # 4. Generate audio from the LLM response using the TTS service
    audio_url = generate_audio_from_text(llm_response_text)
    if not audio_url:
        return await generate_error_audio_response()

    # 5. Send the successful response back to the client
    response_data = ChatResponse(
        audio_url=audio_url,
        user_transcript=user_query,
        llm_response=llm_response_text,
    )
    return JSONResponse(content=response_data.model_dump())


# --- API Endpoints ---
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serves the main HTML page."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/agent/chat_audio/{session_id}")
async def agent_chat_audio_endpoint(session_id: str, file: UploadFile = File(...)):
    """
    Endpoint for audio-based interaction. It transcribes the audio
    and then passes the text to the unified chat logic.
    """
    try:
        audio_data = await file.read()
        
        # Call the STT service to get the transcript
        transcript_text = transcribe_audio(audio_data)

        if not transcript_text:
            # Handle transcription failure with a specific audio message
            return await generate_error_audio_response(settings.TRANSCRIPTION_ERROR_MESSAGE)

        return await unified_chat_logic(session_id, transcript_text)

    except Exception as e:
        print(f"❌ [Session: {session_id}] Audio processing error: {e}")
        return await generate_error_audio_response()

@app.post("/agent/chat_text/{session_id}", response_model=ChatResponse)
async def agent_chat_text_endpoint(session_id: str, query: TextQuery):
    """
    Endpoint for text-based interaction. It directly passes
    the text to the unified chat logic.
    """
    return await unified_chat_logic(session_id, query.query)
