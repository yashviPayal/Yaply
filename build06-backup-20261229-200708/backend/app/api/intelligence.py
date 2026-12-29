"""Optional intelligence endpoints; existing Build 04 routes remain unchanged."""
from typing import Optional
from fastapi import APIRouter, Header, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from ..main_auth import verify_supabase_token
from ..services.ai.topics import generate_topics
from ..services.ai.discussion import next_discussion_turn, evaluate_discussion_response

router = APIRouter(prefix="/api/intelligence", tags=["Intelligence"])

class TopicsRequest(BaseModel):
    language: str = Field(pattern="^(en|hi)$")
    interests: list[str] = Field(default_factory=list, max_length=8)
    goals: list[str] = Field(default_factory=list, max_length=8)
    difficulty: str = Field(default="adaptive", max_length=30)

class DiscussionRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=1000)
    turns: list[dict] = Field(default_factory=list, max_length=8)
    language: str = Field(pattern="^(en|hi)$")
    interface_language: str = Field(default="en", pattern="^(en|hi)$")

@router.post("/topics")
async def topics(payload: TopicsRequest, authorization: Optional[str] = Header(default=None)):
    await verify_supabase_token(authorization)
    try:
        topics_result = await run_in_threadpool(generate_topics, payload.language, payload.interests, payload.difficulty, None, payload.goals)
        return {"topics": topics_result}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post("/discussion/next")
async def discussion_next(payload: DiscussionRequest, authorization: Optional[str] = Header(default=None)):
    await verify_supabase_token(authorization)
    try:
        return await run_in_threadpool(
            next_discussion_turn,
            payload.prompt, payload.turns, payload.language, payload.interface_language,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


class DiscussionResponseRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=1000)
    transcript: str = Field(min_length=1, max_length=5000)
    turns: list[dict] = Field(default_factory=list, max_length=8)
    language: str = Field(pattern="^(en|hi)$")
    interface_language: str = Field(default="en", pattern="^(en|hi)$")

@router.post("/discussion/respond")
async def discussion_respond(payload: DiscussionResponseRequest, authorization: Optional[str] = Header(default=None)):
    await verify_supabase_token(authorization)
    try:
        return await run_in_threadpool(
            evaluate_discussion_response, payload.prompt, payload.transcript,
            payload.turns, payload.language, payload.interface_language,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
