import os
import sys

# Force UTF-8 stdio so Hindi/Indic text logs cleanly on Windows and old shells.
os.environ["PYTHONIOENCODING"] = "utf-8"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from config import settings
from schemas import ChatResponse, TextQuery
from services.llm_service import get_llm_response
from services.stt_service import transcribe_audio
from services.tts_service import generate_audio_from_text


# --- In-Memory Datastore ---
# Per-session chat history. Acceptable for the single-tenant demo; replaced
# with Postgres-backed sessions in the multi-tenant refactor.
chat_histories: dict = {}


# --- FastAPI App ---
app = FastAPI(title="AI Voice Agent API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# --- Helpers ---


async def _error_audio_response(
    message: str = settings.FALLBACK_MESSAGE,
    status_code: int = 500,
) -> JSONResponse:
    """
    Build a fallback JSON response with synthesized error audio.

    If TTS also fails, we degrade to a plain text error so the frontend at
    least gets a usable response.
    """
    audio_url = generate_audio_from_text(message, is_error_message=True)
    if audio_url:
        return JSONResponse(
            status_code=status_code,
            content={
                "audio_url": audio_url,
                "text": message,
                "is_error": True,
            },
        )

    return JSONResponse(
        status_code=status_code,
        content={
            "detail": "A critical error occurred and a fallback could not be generated.",
            "is_error": True,
        },
    )


async def _chat_pipeline(session_id: str, user_query: str) -> JSONResponse:
    """
    Run the core pipeline: history -> LLM -> TTS -> response.

    Pulled out so both /chat_audio and /chat_text endpoints share logic.
    """
    if not user_query or not user_query.strip():
        return JSONResponse(
            status_code=400,
            content={"detail": "Query cannot be empty.", "is_error": True},
        )

    history = chat_histories.setdefault(session_id, [])

    llm_text = get_llm_response(user_query, history)
    if not llm_text:
        return await _error_audio_response()

    audio_url = generate_audio_from_text(llm_text)
    if not audio_url:
        return await _error_audio_response()

    # Append both turns only after we are confident the response will be
    # delivered. Avoids saving turns that the user never heard due to TTS
    # failures partway through.
    history.append({"role": "user", "parts": [user_query]})
    history.append({"role": "model", "parts": [llm_text]})

    response_data = ChatResponse(
        audio_url=audio_url,
        user_transcript=user_query,
        llm_response=llm_text,
    )
    return JSONResponse(content=response_data.model_dump())


# --- Endpoints ---


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the chat UI."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/healthz")
async def healthz():
    """Liveness probe."""
    return {"status": "ok", "version": app.version}


@app.post("/agent/chat_audio/{session_id}")
async def agent_chat_audio_endpoint(session_id: str, file: UploadFile = File(...)):
    """
    Voice-in, voice-out endpoint. Transcribes the upload, runs the pipeline.
    """
    try:
        audio_data = await file.read()
        filename = file.filename or "recording.webm"

        transcript = transcribe_audio(audio_data, filename=filename)
        if not transcript:
            return await _error_audio_response(
                settings.TRANSCRIPTION_ERROR_MESSAGE,
                status_code=200,  # treat as a user-facing prompt, not a server error
            )

        return await _chat_pipeline(session_id, transcript)

    except Exception as e:
        print(f"ERROR [session={session_id}] audio processing failed: {e}")
        return await _error_audio_response()


@app.post("/agent/chat_text/{session_id}", response_model=ChatResponse)
async def agent_chat_text_endpoint(session_id: str, query: TextQuery):
    """
    Text-in, voice-out endpoint. Useful for testing the pipeline without
    needing microphone access.
    """
    return await _chat_pipeline(session_id, query.query)
