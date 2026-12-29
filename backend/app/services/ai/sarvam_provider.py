"""Sarvam adapter. Other providers can implement the same methods later."""
import json
import tempfile
from pathlib import Path
from typing import Any

from .config import (
    SARVAM_LLM_MODEL, SARVAM_STT_MODEL, SARVAM_TTS_MODEL,
    require_api_key,
)

class SarvamProvider:
    def __init__(self) -> None:
        # Lazy import keeps deterministic fallback and local tests usable without the SDK.
        try:
            from sarvamai import SarvamAI
        except ImportError as exc:
            raise RuntimeError("Sarvam SDK is missing. Install backend/requirements.txt.") from exc
        self._client = SarvamAI(api_subscription_key=require_api_key())

    def transcribe(self, audio_path: str, language: str) -> dict[str, Any]:
        language_code = "hi-IN" if language == "hi" else "en-IN"
        with tempfile.TemporaryDirectory(prefix="yaply-saaras-") as output_dir:
            job = self._client.speech_to_text_job.create_job(
                model=SARVAM_STT_MODEL, mode="verbatim", language_code=language_code
            )
            job.upload_files(file_paths=[audio_path])
            job.start()
            job.wait_until_complete()
            job.download_outputs(output_dir=output_dir)
            outputs = sorted(Path(output_dir).glob("*.json"))
            if not outputs:
                raise RuntimeError("Speech recognition completed without a transcript.")
            payload = json.loads(outputs[0].read_text(encoding="utf-8"))
            transcript = str(payload.get("transcript") or "").strip()
            if not transcript:
                raise RuntimeError("No clear speech was detected. Please try recording again.")
            return {
                "transcript": transcript,
                "language_code": payload.get("language_code"),
                "request_id": payload.get("request_id"),
            }

    def complete_json(self, system_prompt: str, user_payload: dict, max_tokens: int = 1200) -> str:
        response = self._client.chat.completions_v2(
            model=SARVAM_LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
            ],
            temperature=0.2,
            max_tokens=max_tokens,
            reasoning_effort=None,
        )
        content = response.choices[0].message.content
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("The coaching model returned an empty response.")
        return content.strip()

    def speak(self, text: str, language: str) -> str:
        language_code = "hi-IN" if language == "hi" else "en-IN"
        speaker = "kavya_hi_conversational" if language == "hi" else "simran_en_customer"
        response = self._client.text_to_speech.convert(
            text=text[:2500], model=SARVAM_TTS_MODEL,
            language_code=language_code, speaker=speaker,
        )
        if not getattr(response, "audios", None):
            raise RuntimeError("Text-to-speech returned no audio.")
        return response.audios[0]
