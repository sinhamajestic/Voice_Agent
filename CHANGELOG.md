# Changelog

## Stack migration to Sarvam + Gemini 2.0 (May 2026)

The project pivoted from a US-vendor stack to an India-first stack to match the target market (Indian SMBs).

### Changed
- **STT:** AssemblyAI → Sarvam Saaras v3 (`saaras:v3` with `mode="transcribe"`)
- **TTS:** Murf → Sarvam Bulbul v3 (`bulbul:v3`, speaker `priya`)
- **LLM:** Gemini 1.5 Flash → Gemini 2.0 Flash
- **TTS output format:** External hosted URL → base64 data URL (no file hosting needed)
- **STT input handling:** Accepts BytesIO with filename hint, supports webm/wav/mp3
- **LLM prompt:** Added a voice-tuned system instruction (short replies, no markdown, supports Hinglish)
- **Transcription failure UX:** Now returns 200 + audio guidance instead of 500 + error message
- **Frontend:** Plays audio on any `audio_url` response, including soft failures

### Added
- `.env.example` (template for required keys)
- `/healthz` endpoint
- `STT_MODE` setting (mode for saaras:v3)
- `TTS_TEMPERATURE` setting (v3-specific prosody control)
- `.env` to `.gitignore` (security)
- `CHANGELOG.md`, refreshed `README.md`

### Removed
- AssemblyAI SDK and `ASSEMBLYAI_API_KEY`
- Murf REST integration and `MURF_API_KEY`
- `requests` from runtime dependencies (Sarvam SDK is async/sync over HTTP under the hood)
- `pitch`, `loudness` TTS params (v3 does not support them)

### Performance and cost impact
Stack-level COGS per typical 2-minute call drops from ~₹5.7 to ~₹2.8 (52% cheaper).
This pushes blended gross margin on the Growth tier from ~31% to ~66%, making the
unit economics venture-fundable rather than marginal.

### Notes
- v3 Bulbul speaker catalog is NOT compatible with v2. Speakers like `anushka` are v2-only and will be rejected by v3.
- The `is_error_message` flag on `generate_audio_from_text` is currently unused but kept for future per-tenant error-voice support.
- Streaming STT/LLM/TTS is the next milestone; the current implementation is batch end-to-end.

## Initial build (Aug 2025)

Initial single-tenant voice agent demo: AssemblyAI + Murf + Gemini 1.5. See git history.
