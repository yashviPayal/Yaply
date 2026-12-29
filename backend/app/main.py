"""Yaply Build 05 API entry point. Routes delegate to focused services."""
import os
import tempfile
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

load_dotenv()

from .main_auth import verify_supabase_token
from .api.intelligence import router as intelligence_router
from .services.ai.config import ENABLE_LLM, ENABLE_TTS
from .services.ai.sarvam_provider import SarvamProvider
from .services.ai.coach import analyze_attempt
from .services.ai.text_analysis import compare_reading, compact_history

ALLOWED_ORIGINS = [
    item.strip() for item in os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",") if item.strip()
]
app = FastAPI(
    title="Yaply API", version="0.5.0",
    description="Yaply speech transcription and communication coaching API",
)
app.add_middleware(
    CORSMiddleware, allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False, allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(intelligence_router)

ALLOWED_ACTIVITIES = {"daily-yap", "read-aloud", "lets-discuss", "pronunciation"}
MAX_AUDIO_BYTES = 25 * 1024 * 1024
ALLOWED_AUDIO_SUFFIXES = {".webm", ".ogg", ".mp4", ".m4a", ".mp3", ".wav", ".aac", ".flac"}

class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language: str = Field(pattern="^(en|hi)$")

def _transcribe(path: str, language: str) -> dict:
    provider = SarvamProvider()
    return provider.transcribe(path, language)

def _speak(text: str, language: str) -> str:
    provider = SarvamProvider()
    return provider.speak(text, language)

@app.get("/")
def root():
    return {"name": "Yaply API", "version": "0.5.0", "status": "ok"}

@app.get("/health")
def health():
    from .services.ai.config import SARVAM_API_KEY
    from .main_auth import SUPABASE_URL, SUPABASE_ANON_KEY
    return {
        "status": "healthy",
        "sarvam_configured": bool(SARVAM_API_KEY),
        "supabase_configured": bool(SUPABASE_URL and SUPABASE_ANON_KEY),
        "llm_enabled": ENABLE_LLM,
        "tts_enabled": ENABLE_TTS,
    }

@app.post("/api/transcribe")
async def transcribe(
    audio: UploadFile = File(...),
    duration_seconds: float = Form(...),
    language: str = Form("en"),
    prompt: str = Form(""),
    activity: str = Form("daily-yap"),
    reference_text: str = Form(""),
    interface_language: str = Form(""),
    history_context: str = Form("[]"),
    authorization: Optional[str] = Header(default=None),
):
    claims = await verify_supabase_token(authorization)
    if not (0 < duration_seconds <= 65):
        raise HTTPException(status_code=400, detail="Recording must be between 1 and 60 seconds.")
    if language not in {"en", "hi"}:
        raise HTTPException(status_code=400, detail="Language must be en or hi.")
    if activity not in ALLOWED_ACTIVITIES:
        raise HTTPException(status_code=400, detail="Unsupported practice activity.")
    if len(prompt) > 1500 or len(reference_text) > 5000:
        raise HTTPException(status_code=413, detail="Practice text is too long.")
    contents = await audio.read(MAX_AUDIO_BYTES + 1)
    await audio.close()
    if not contents:
        raise HTTPException(status_code=400, detail="The audio recording is empty.")
    if len(contents) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Recording is too large. Keep it under 25 MB.")
    suffix = Path(audio.filename or "recording.webm").suffix.lower()
    if suffix not in ALLOWED_AUDIO_SUFFIXES:
        suffix = ".webm"
    if interface_language and interface_language not in {"en", "hi"}:
        raise HTTPException(status_code=400, detail="Interface language must be en or hi.")
    if len(history_context) > 16000:
        raise HTTPException(status_code=413, detail="Practice history context is too large.")
    try:
        history = __import__("json").loads(history_context or "[]")
        if not isinstance(history, list):
            history = []
    except (ValueError, TypeError):
        history = []
    # Anonymous sessions intentionally do not receive saved-history context.
    if claims.get("is_anonymous") is True:
        history = []
    history = compact_history(history, limit=8)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(prefix="yaply-", suffix=suffix, delete=False) as temp:
            temp.write(contents)
            temp_path = temp.name
        stt_result = await run_in_threadpool(_transcribe, temp_path, language)
        transcript = stt_result["transcript"]
        feedback = await run_in_threadpool(
            analyze_attempt, transcript, duration_seconds, language,
            interface_language if interface_language in {"en", "hi"} else language,
            prompt, activity, history,
        )
        feedback["language_code"] = stt_result.get("language_code")
        if stt_result.get("request_id"):
            feedback["transcription_request_id"] = str(stt_result["request_id"])[:100]
        if reference_text.strip() and activity in {"read-aloud", "pronunciation"}:
            feedback["pronunciation"] = compare_reading(reference_text[:5000], transcript)
        return {"transcript": transcript, "feedback": feedback, "user_id": claims["id"]}
    except HTTPException:
        raise
    except Exception as exc:
        # Keep provider internals, paths and secrets out of user-facing errors.
        print(f"[Yaply transcription] {type(exc).__name__}")
        raise HTTPException(
            status_code=502,
            detail="Yaply could not process this recording. Please retry; if it continues, check the backend logs.",
        ) from exc
    finally:
        if temp_path:
            try:
                os.remove(temp_path)
            except OSError:
                print("[Yaply cleanup] Temporary audio cleanup failed.")

@app.post("/api/speak")
async def speak_feedback(payload: SpeakRequest, authorization: Optional[str] = Header(default=None)):
    await verify_supabase_token(authorization)
    if not ENABLE_TTS:
        raise HTTPException(status_code=503, detail="Bulbul audio feedback is currently disabled.")
    try:
        audio_base64 = await run_in_threadpool(_speak, payload.text, payload.language)
        return {"audio_base64": audio_base64, "content_type": "audio/wav"}
    except Exception as exc:
        print(f"[Yaply TTS] {type(exc).__name__}")
        raise HTTPException(status_code=502, detail="Bulbul could not generate speech for this request.") from exc
