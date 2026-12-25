from pydantic import BaseModel


class ChallengeCreate(BaseModel):
    title: str
    prompt: str
    difficulty: str = "medium"
    category: str


class ChallengeResponse(BaseModel):
    id: int
    title: str
    prompt: str
    difficulty: str
    category: str

    class Config:
        from_attributes = True