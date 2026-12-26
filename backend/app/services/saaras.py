import json
import os
import tempfile
from pathlib import Path


def transcribe_with_saaras(audio_path: str) -> dict:
    """Transcribe a recording up to 60 seconds with Saaras v4 Batch API."""
    api_key = os.getenv("SARVAM_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is missing. Add it to backend/.env and restart the API.")

    try:
        from sarvamai import SarvamAI
    except ImportError as exc:
        raise RuntimeError("Sarvam SDK is not installed. Run: python -m pip install -r requirements.txt") from exc

    client = SarvamAI(api_subscription_key=api_key)
    source = Path(audio_path)

    with tempfile.TemporaryDirectory(prefix="yaply-saaras-") as temp_dir:
        output_dir = Path(temp_dir) / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        job = client.speech_to_text_job.create_job(
            model=os.getenv("SARVAM_MODEL", "saaras:v4"),
            mode=os.getenv("SARVAM_MODE", "verbatim"),
        )
        job.upload_files(file_paths=[str(source)])
        job.start()
        job.wait_until_complete()
        job.download_outputs(output_dir=str(output_dir))

        output_files = sorted(output_dir.glob("*.json"))
        if not output_files:
            raise RuntimeError("Saaras completed but did not return a transcript file.")

        payload = json.loads(output_files[0].read_text(encoding="utf-8"))
        transcript = str(payload.get("transcript") or "").strip()
        if not transcript:
            raise RuntimeError("Saaras returned an empty transcript. Please try recording again.")
        return {
            "transcript": transcript,
            "language_code": payload.get("language_code"),
            "request_id": payload.get("request_id"),
        }
