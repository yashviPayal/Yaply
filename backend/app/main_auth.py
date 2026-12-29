"""Supabase access-token verification shared by API routers."""
import os
from typing import Optional
import httpx
from fastapi import HTTPException

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "").strip()

async def verify_supabase_token(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Please sign in to Yaply and try again.")
    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        raise HTTPException(status_code=500, detail="Yaply authentication is not configured on the server.")
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Your Yaply session is invalid or expired.")
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(15.0, connect=5.0)) as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",
                headers={"apikey": SUPABASE_ANON_KEY, "Authorization": f"Bearer {token}"},
            )
    except httpx.TimeoutException as exc:
        raise HTTPException(status_code=504, detail="Supabase verification timed out. Please retry.") from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=502, detail="Yaply could not reach Supabase Auth.") from exc
    if response.status_code == 200:
        try:
            return response.json()
        except ValueError as exc:
            raise HTTPException(status_code=502, detail="Supabase returned an unexpected response.") from exc
    if response.status_code == 401:
        raise HTTPException(status_code=401, detail="Your Yaply session is invalid or expired.")
    raise HTTPException(status_code=502, detail=f"Supabase session verification failed (HTTP {response.status_code}).")
