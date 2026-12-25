from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..models.attempt import Attempt
from ..models.user import User
from ..models.challenge import Challenge
from ..schemas.attempt import AttemptCreate, AttemptResponse


router = APIRouter(
    prefix="/attempts",
    tags=["Attempts"]
)


UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post(
    "/",
    response_model=AttemptResponse
)
def create_attempt(
    attempt: AttemptCreate,
    db: Session = Depends(get_db)
):
    # Check user
    user = db.query(User).filter(
        User.id == attempt.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Check challenge
    challenge = db.query(Challenge).filter(
        Challenge.id == attempt.challenge_id
    ).first()

    if not challenge:
        raise HTTPException(
            status_code=404,
            detail="Challenge not found"
        )

    # Create attempt
    new_attempt = Attempt(
        user_id=attempt.user_id,
        challenge_id=attempt.challenge_id
    )

    db.add(new_attempt)
    db.commit()
    db.refresh(new_attempt)

    return new_attempt


@router.get(
    "/",
    response_model=list[AttemptResponse]
)
def get_attempts(
    db: Session = Depends(get_db)
):
    return db.query(Attempt).all()


@router.get(
    "/{attempt_id}",
    response_model=AttemptResponse
)
def get_attempt(
    attempt_id: int,
    db: Session = Depends(get_db)
):
    attempt = db.query(Attempt).filter(
        Attempt.id == attempt_id
    ).first()

    if not attempt:
        raise HTTPException(
            status_code=404,
            detail="Attempt not found"
        )

    return attempt


@router.post(
    "/{attempt_id}/audio"
)
async def upload_audio(
    attempt_id: int,
    audio: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Find attempt
    attempt = db.query(Attempt).filter(
        Attempt.id == attempt_id
    ).first()

    if not attempt:
        raise HTTPException(
            status_code=404,
            detail="Attempt not found"
        )

    # Get file extension
    extension = Path(audio.filename or "").suffix

    if not extension:
        extension = ".webm"

    # Save file
    file_path = UPLOAD_DIR / f"attempt_{attempt_id}{extension}"

    contents = await audio.read()

    with open(file_path, "wb") as file:
        file.write(contents)

    # Save path in database
    attempt.audio_path = str(file_path)

    db.commit()
    db.refresh(attempt)

    return {
        "message": "Audio uploaded successfully",
        "attempt_id": attempt_id,
        "audio_path": str(file_path)
    }