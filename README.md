# Voice AI for Indian Small Businesses

A configurable AI voice agent built for Indian SMBs: clinics, salons, real estate offices, home services, restaurants, fitness studios. The agent speaks English, Hindi, and Hinglish, handles inbound voice and web-chat interactions, and is the foundation for a multi-tenant SaaS product.

This repo is the working prototype. The roadmap to a sellable product lives in `/docs` (PRD, research, monetization plan).

## What it does today

A single user can speak into the browser. The backend:

1. Transcribes speech via **Sarvam Saaras v3** (native Indian-language STT with code-mixing).
2. Generates a reply via **Google Gemini 2.0 Flash** with a voice-tuned system prompt (short, plain-spoken, no markdown).
3. Synthesizes a reply via **Sarvam Bulbul v3** (Indian voice personas, 11 languages, telephony-grade).
4. Plays the response back to the user with conversation history preserved per session.

What it does NOT do yet: multi-tenant, WhatsApp channel, phone numbers, owner dashboard, streaming. See the PRD for the full roadmap.

## Architecture

```
Browser  ──speech──▶  FastAPI  ──audio bytes──▶  Sarvam Saaras (STT)
                       │                              │
                       │                              transcript
                       │                              ▼
                       │                         Gemini 2.0 Flash (LLM)
                       │                              │
                       │                              reply text
                       │                              ▼
                       ◀──base64 audio data URL──  Sarvam Bulbul (TTS)
```

Single FastAPI app. Services are isolated in `services/` so swapping providers is one file each.

## Tech stack

| Layer | Tech | Why |
|-------|------|-----|
| Backend | Python 3.10+, FastAPI | Async, lightweight, good for streaming later |
| STT | Sarvam Saaras v3 | Native Indian-language quality, telephony-tuned, INR billing |
| LLM | Google Gemini 2.0 Flash | Cheap, fast, multilingual including Hinglish |
| TTS | Sarvam Bulbul v3 | Native Indian voices, code-mixing, 24 kHz output |
| Frontend | Vanilla JS + Tailwind CDN | No build step, instant iteration |
| Templating | Jinja2 | Single template, simple |

Stack picked for the Indian-SMB market: India-native vendors where it matters most (voice quality), INR billing where possible, sub-2s latency target.

## Setup

### Prereqs
- Python 3.10 or higher
- Modern Chromium-based browser (Mic API)
- Sarvam API key from <https://dashboard.sarvam.ai>
- Gemini API key from <https://aistudio.google.com/apikey>

### Install

```bash
git clone https://github.com/sinhamajestic/voice-agent.git
cd voice-agent
python -m venv venv
source venv/bin/activate          # macOS/Linux
# venv\Scripts\activate           # Windows
pip install -r req.txt
```

### Configure

```bash
cp .env.example .env
# Edit .env and fill in real keys
```

`.env` contents:
```
SARVAM_API_KEY=your_sarvam_key
GEMINI_API_KEY=your_gemini_key
```

`.env` is gitignored. Never commit real keys.

### Run

```bash
uvicorn main:app --reload
```

Open <http://localhost:8000>, click the mic, speak.

## Project layout

```
voice_agent/
├── main.py                  # FastAPI app + routes
├── config.py                # All settings via pydantic-settings
├── schemas.py               # Request / response models
├── services/
│   ├── stt_service.py       # Sarvam Saaras v3 transcription
│   ├── llm_service.py       # Gemini 2.0 Flash with voice-tuned prompt
│   └── tts_service.py       # Sarvam Bulbul v3 synthesis
├── templates/
│   └── index.html           # Single-page UI
├── static/
│   ├── script.js            # Recording, state machine, audio playback
│   └── style.css            # Mic button animations
├── .env.example             # Keys template (real .env is gitignored)
├── req.txt                  # Python dependencies
└── README.md
```

## API

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/` | Web UI |
| `GET` | `/healthz` | Liveness probe |
| `POST` | `/agent/chat_audio/{session_id}` | Speech in, speech-and-text out |
| `POST` | `/agent/chat_text/{session_id}` | Text in, speech-and-text out |

Response shape:
```json
{
  "audio_url": "data:audio/wav;base64,UklGRi...",
  "user_transcript": "what are your timings",
  "llm_response": "We are open from 9 AM to 7 PM, Monday to Saturday."
}
```

`audio_url` is a base64 data URL playable directly in `<audio>.src`. No external file hosting needed.

## Migration notes

This codebase previously used AssemblyAI (STT) + Murf (TTS) + Gemini 1.5 Flash. Migrated to Sarvam + Gemini 2.0 to:
- Cut per-call cost roughly in half (4 INR/min → ~2 INR/min blended)
- Get natively Indian voices for the target market
- Consolidate to two vendors (Sarvam + Google), both India-friendly
- Use a TTS model that handles Hinglish code-mixing out of the box

See commit history for the diff.

## Roadmap

The full product plan lives in the design docs (separate from this repo, currently). Headlines:

- **V0 (this repo, current):** Working single-tenant voice demo on the new stack.
- **V0.1:** Streaming STT + LLM + TTS to push latency under 2 seconds end-to-end.
- **V1 (next 8 weeks):** Multi-tenant refactor, onboarding wizard, RAG knowledge base, dashboard with transcripts and leads, 2 vertical templates (dental, salon), web widget channel, design partners onboarded.
- **V1.5:** WhatsApp Business API channel, Hindi+Hinglish polish, billing.
- **V2:** Inbound phone via Exotel, more verticals, owner analytics.

## Contributing

This is an in-progress product. Issues and PRs welcome, but feature requests are best directed via the issues tab so they can be prioritized against the roadmap.

## Acknowledgments

- **Sarvam AI** for STT and TTS that actually sound Indian
- **Google Gemini** for the LLM
- **FastAPI** and **Tailwind** for not getting in the way
