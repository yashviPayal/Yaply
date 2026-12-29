"""Central configuration for replaceable AI providers."""
import os

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "").strip()
SARVAM_STT_MODEL = os.getenv("SARVAM_MODEL", "saaras:v4").strip() or "saaras:v4"
SARVAM_LLM_MODEL = os.getenv("SARVAM_LLM_MODEL", "sarvam-105b").strip() or "sarvam-105b"
SARVAM_TTS_MODEL = os.getenv("SARVAM_TTS_MODEL", "bulbul:v4-flash").strip() or "bulbul:v4-flash"
ENABLE_LLM = os.getenv("SARVAM_ENABLE_105B", "true").strip().lower() in {"1", "true", "yes", "on"}
ENABLE_TTS = os.getenv("SARVAM_ENABLE_BULBUL", "true").strip().lower() in {"1", "true", "yes", "on"}

def require_api_key() -> str:
    if not SARVAM_API_KEY:
        raise RuntimeError("Sarvam is not configured. Add SARVAM_API_KEY to backend/.env.")
    return SARVAM_API_KEY
