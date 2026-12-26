from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class AttemptCreate(BaseModel):
    user_id: int
    challenge_id: int


class AttemptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    challenge_id: int
    audio_path: Optional[str] = None
    transcript: Optional[str] = None
    duration_seconds: Optional[float] = None
    score: Optional[float] = None
    feedback: Optional[str] = None
    created_at: Optional[datetime] = None
