from pydantic import BaseModel
from typing import Optional


class AttemptCreate(BaseModel):
    user_id: int
    challenge_id: int


class AttemptResponse(BaseModel):
    id: int
    user_id: int
    challenge_id: int

    audio_path: Optional[str] = None
    transcript: Optional[str] = None
    duration_seconds: Optional[float] = None
    score: Optional[float] = None
    feedback: Optional[str] = None

    class Config:
        from_attributes = True