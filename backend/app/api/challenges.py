from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..models.challenge import Challenge
from ..schemas.challenge import ChallengeCreate, ChallengeResponse


router = APIRouter(
    prefix="/challenges",
    tags=["Challenges"]
)


@router.post(
    "/",
    response_model=ChallengeResponse
)
def create_challenge(
    challenge: ChallengeCreate,
    db: Session = Depends(get_db)
):
    new_challenge = Challenge(
        title=challenge.title,
        prompt=challenge.prompt,
        difficulty=challenge.difficulty,
        category=challenge.category
    )

    db.add(new_challenge)
    db.commit()
    db.refresh(new_challenge)

    return new_challenge


@router.get(
    "/",
    response_model=list[ChallengeResponse]
)
def get_challenges(
    db: Session = Depends(get_db)
):
    return db.query(Challenge).all()


@router.get(
    "/{challenge_id}",
    response_model=ChallengeResponse
)
def get_challenge(
    challenge_id: int,
    db: Session = Depends(get_db)
):
    challenge = db.query(Challenge).filter(
        Challenge.id == challenge_id
    ).first()

    if not challenge:
        raise HTTPException(
            status_code=404,
            detail="Challenge not found"
        )

    return challenge