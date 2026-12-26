import json
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from ..db.database import get_db
from ..models.attempt import Attempt
from ..models.challenge import Challenge
from ..models.user import User
from ..schemas.attempt import AttemptCreate, AttemptResponse
from ..services.feedback import evaluate_transcript
from ..services.saaras import transcribe_with_saaras

router = APIRouter(prefix="/attempts", tags=["Attempts"])
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_AUDIO_BYTES = 25 * 1024 * 1024


@router.post("/", response_model=AttemptResponse)
def create_attempt(attempt: AttemptCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == attempt.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    challenge = db.query(Challenge).filter(Challenge.id == attempt.challenge_id).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    new_attempt = Attempt(user_id=attempt.user_id, challenge_id=attempt.challenge_id)
    db.add(new_attempt)
    db.commit()
    db.refresh(new_attempt)
    return new_attempt


@router.get("/", response_model=list[AttemptResponse])
def get_attempts(user_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(Attempt)
    if user_id is not None:
        query = query.filter(Attempt.user_id == user_id)
    return query.order_by(Attempt.created_at.desc()).limit(100).all()


@router.get("/{attempt_id}", response_model=AttemptResponse)
def get_attempt(attempt_id: int, db: Session = Depends(get_db)):
    attempt = db.query(Attempt).filter(Attempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")
    return attempt


@router.post("/{attempt_id}/audio", response_model=AttemptResponse)
async def upload_audio(
    attempt_id: int,
    audio: UploadFile = File(...),
    duration_seconds: float = Form(0),
    db: Session = Depends(get_db),
):
    attempt = db.query(Attempt).filter(Attempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")
    if duration_seconds <= 0 or duration_seconds > 65:
        raise HTTPException(status_code=400, detail="Recording duration must be between 1 and 60 seconds.")

    contents = await audio.read()
    if not contents:
        raise HTTPException(status_code=400, detail="The audio recording is empty.")
    if len(contents) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Recording is too large. Please keep it under 25 MB.")

    suffix = Path(audio.filename or "recording.webm").suffix.lower()
    if suffix not in {".webm", ".ogg", ".mp4", ".m4a", ".mp3", ".wav", ".aac", ".flac"}:
        suffix = ".webm"
    file_path = UPLOAD_DIR / f"attempt_{attempt_id}_{uuid4().hex}{suffix}"
    file_path.write_bytes(contents)
    attempt.audio_path = str(file_path)
    attempt.duration_seconds = duration_seconds
    db.commit()

    challenge = db.query(Challenge).filter(Challenge.id == attempt.challenge_id).first()
    try:
        result = await run_in_threadpool(transcribe_with_saaras, str(file_path))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Saaras transcription failed: {str(exc)}") from exc

    transcript = result["transcript"]
    feedback = evaluate_transcript(transcript, duration_seconds, challenge.prompt if challenge else "")
    feedback["language_code"] = result.get("language_code")
    feedback["transcription_request_id"] = result.get("request_id")
    attempt.transcript = transcript
    attempt.score = float(feedback["score"])
    attempt.feedback = json.dumps(feedback, ensure_ascii=False)
    db.commit()
    db.refresh(attempt)
    return attempt
