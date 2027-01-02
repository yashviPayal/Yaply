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

@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), geolocation=(), microphone=(self)")
    return response

ALLOWED_ACTIVITIES = {"daily-yap", "read-aloud", "lets-discuss", "pronunciation"}
MAX_AUDIO_BYTES = 25 * 1024 * 1024
ALLOWED_AUDIO_SUFFIXES = {".webm", ".ogg", ".mp4", ".m4a", ".mp3", ".wav", ".aac", ".flac"}
ALLOWED_AUDIO_TYPES = {"audio/webm", "audio/ogg", "audio/mp4", "audio/m4a", "audio/mpeg", "audio/wav", "audio/x-wav", "audio/aac", "audio/flac", "application/octet-stream"}

from .security import enforce_rate_limit

class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language: str = Field(pattern="^(en|hi)$")

def _looks_like_audio(contents: bytes) -> bool:
    """Reject obvious non-audio uploads even when a client spoofs the MIME type."""
    head = contents[:16]
    return (
        head.startswith(b"\x1aE\xdf\xa3") or  # WebM / Matroska
        head.startswith(b"OggS") or
        head.startswith(b"RIFF") or
        b"ftyp" in head or  # MP4 / M4A
        head.startswith(b"ID3") or
        (len(head) >= 2 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0) or  # MP3/AAC frame
        head.startswith(b"fLaC")
    )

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
    enforce_rate_limit(str(claims["id"]), "transcribe", 12)
    if not (0 < duration_seconds <= 65):
        raise HTTPException(status_code=400, detail="Recording must be between 1 and 60 seconds.")
    if language not in {"en", "hi"}:
        raise HTTPException(status_code=400, detail="Language must be en or hi.")
    if activity not in ALLOWED_ACTIVITIES:
        raise HTTPException(status_code=400, detail="Unsupported practice activity.")
    if len(prompt) > 1500 or len(reference_text) > 5000:
        raise HTTPException(status_code=413, detail="Practice text is too long.")
    content_type = (audio.content_type or "application/octet-stream").split(";", 1)[0].strip().lower()
    if content_type not in ALLOWED_AUDIO_TYPES:
        await audio.close()
        raise HTTPException(status_code=415, detail="Unsupported audio format. Record using a supported browser audio format.")
    contents = await audio.read(MAX_AUDIO_BYTES + 1)
    await audio.close()
    if not contents:
        raise HTTPException(status_code=400, detail="The audio recording is empty.")
    if len(contents) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Recording is too large. Keep it under 25 MB.")
    if not _looks_like_audio(contents):
        raise HTTPException(status_code=415, detail="The uploaded file does not look like a supported audio recording.")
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
            alignment = compare_reading(reference_text[:5000], transcript)
            feedback["pronunciation"] = alignment
            # For reading/pronunciation drills, the displayed score is exactly the
            # recognition-based word alignment percentage, not the generic heuristic.
            feedback["score"] = alignment["accuracy_percent"]
            feedback["score_label"] = "reference_word_match"
            feedback["score_breakdown"] = {
                "method": "reference_text_sequence_alignment",
                "is_validated_communication_score": False,
                "maximum": 100,
                "components": {
                    "matched_words": alignment.get("matched_word_count", alignment["recognized_word_count"]),
                    "reference_words": alignment["reference_word_count"],
                    "missed_words": len(alignment["missed_words"]),
                    "different_or_extra_words": len(alignment["different_or_extra_words"]),
                },
                "formula": "matched reference words / total reference words × 100",
                "note": "A speech-recognition text match only; it is not phoneme-level pronunciation accuracy.",
            }
            missed = alignment["missed_words"]
            changed = alignment["different_or_extra_words"]
            if activity == "read-aloud":
                feedback["summary"] = f"Speech recognition matched {alignment['recognized_word_count']} of {alignment['reference_word_count']} reference words."
                feedback["strengths"] = [f"{alignment['recognized_word_count']} reference words were recognised in sequence."] if alignment["recognized_word_count"] else ["Your recording was received; no reference words could be matched."]
                feedback["improvements"] = []
                if missed:
                    feedback["improvements"].append("Review the words not recognised: " + ", ".join(missed[:8]) + ".")
                if changed:
                    feedback["improvements"].append("Check these substitutions or extra recognised words: " + ", ".join(changed[:8]) + ".")
                if not feedback["improvements"]:
                    feedback["improvements"] = ["No word mismatch was found by this transcript comparison."]
                feedback["next_tip"] = ("Repeat the sentence containing " + ", ".join(missed[:4]) + "." if missed else "Try a longer passage to check consistency.")
                feedback["activity_specific_feedback"] = "Read-aloud feedback is based on sequence alignment between the reference text and the speech transcript."
            else:
                feedback["summary"] = f"Speech recognition matched {alignment['recognized_word_count']} of {alignment['reference_word_count']} target words."
                feedback["strengths"] = [f"{alignment['recognized_word_count']} target words matched in sequence."]
                feedback["improvements"] = (["Repeat the target words that were not recognised: " + ", ".join(missed[:8]) + "."] if missed else [])
                if changed:
                    feedback["improvements"].append("Review the recognition differences: " + ", ".join(changed[:8]) + ".")
                if not feedback["improvements"]:
                    feedback["improvements"] = ["No word mismatch was found by this transcript comparison."]
                feedback["next_tip"] = "Repeat the target text once more and compare the recognised words."
                feedback["activity_specific_feedback"] = "This is a recognition-based text comparison, not a phonetic pronunciation assessment."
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
    claims = await verify_supabase_token(authorization)
    enforce_rate_limit(str(claims["id"]), "speak", 30)
    if not ENABLE_TTS:
        raise HTTPException(status_code=503, detail="Bulbul audio feedback is currently disabled.")
    try:
        audio_base64 = await run_in_threadpool(_speak, payload.text, payload.language)
        return {"audio_base64": audio_base64, "content_type": "audio/wav"}
    except Exception as exc:
        print(f"[Yaply TTS] {type(exc).__name__}")
        raise HTTPException(status_code=502, detail="Bulbul could not generate speech for this request.") from exc
