import json
import os
import re
import tempfile
import time
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from fastapi.concurrency import run_in_threadpool
import httpx
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

APP_ENV = os.getenv("APP_ENV", "development")
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "").strip()
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "").strip()
SARVAM_MODEL = os.getenv("SARVAM_MODEL", "saaras:v4")
SARVAM_ENABLE_105B = os.getenv("SARVAM_ENABLE_105B", "true").lower() == "true"
SARVAM_ENABLE_BULBUL = os.getenv("SARVAM_ENABLE_BULBUL", "true").lower() == "true"
ALLOWED_ORIGINS = [item.strip() for item in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if item.strip()]

app = FastAPI(title="Yaply API", version="0.5.0", description="Yaply speech transcription and communication coaching API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

async def verify_supabase_token(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Please sign in to Yaply and try again.")
    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        raise HTTPException(
            status_code=500,
            detail="The Yaply API is missing SUPABASE_URL or SUPABASE_ANON_KEY in backend/.env.",
        )

    token = authorization.split(" ", 1)[1].strip()
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(20.0, connect=8.0)) as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",
                headers={"apikey": SUPABASE_ANON_KEY, "Authorization": f"Bearer {token}"},
            )
    except httpx.TimeoutException as exc:
        print(f"[Supabase Auth] Request timed out: {type(exc).__name__}")
        raise HTTPException(
            status_code=504,
            detail="Yaply's backend timed out while contacting Supabase. Check your connection and try again.",
        ) from exc
    except httpx.RequestError as exc:
        print(f"[Supabase Auth] Network request failed: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail="Yaply's backend could not reach Supabase Auth. Check SUPABASE_URL in backend/.env and restart the backend.",
        ) from exc

    if response.status_code == 200:
        try:
            return response.json()
        except ValueError as exc:
            print("[Supabase Auth] Supabase returned a non-JSON success response.")
            raise HTTPException(status_code=502, detail="Supabase returned an unexpected response while verifying your session.") from exc

    # Log the status and provider message, but never log the user's access token or API key.
    try:
        provider_error = response.json()
    except ValueError:
        provider_error = response.text[:500]
    print(f"[Supabase Auth] Verification rejected: HTTP {response.status_code}; response={provider_error}")

    if response.status_code == 401:
        raise HTTPException(status_code=401, detail="Your Yaply session is invalid or expired. Refresh the page and sign in again.")
    if response.status_code == 403:
        raise HTTPException(
            status_code=502,
            detail="Supabase rejected the backend API key. Make sure backend/.env uses the same Supabase project URL and publishable/anon key as frontend/.env.local, then restart the backend.",
        )
    if response.status_code == 404:
        raise HTTPException(status_code=502, detail="Supabase Auth endpoint was not found. Check SUPABASE_URL in backend/.env.")
    raise HTTPException(
        status_code=502,
        detail=f"Supabase could not verify the Yaply session (HTTP {response.status_code}). Check the backend terminal for details.",
    )


EN_FILLERS = ["um", "uh", "you know", "i mean", "basically", "actually", "like", "kind of", "sort of"]
HI_FILLERS = ["मतलब", "अच्छा", "तो", "यानी", "हम्म", "वो", "देखिए"]


def build_feedback(transcript: str, duration: float, language: str, prompt: str) -> dict:
    text = re.sub(r"\s+", " ", transcript).strip()
    tokens = re.findall(r"[\w']+", text.lower(), flags=re.UNICODE)
    count = len(tokens)
    minutes = max(duration / 60, 0.1)
    wpm = round(count / minutes)
    fillers = HI_FILLERS if language == "hi" else EN_FILLERS
    filler_count = sum(len(re.findall(re.escape(item), text.lower())) for item in fillers)
    unique_ratio = round((len(set(tokens)) / count) * 100) if count else 0
    has_example = bool(re.search(r"for example|for instance|उदाहरण|जैसे कि|मिसाल", text, re.I))
    has_reason = bool(re.search(r"because|since|क्योंकि|इसलिए|इसका कारण", text, re.I))
    has_structure = bool(re.search(r"first|second|finally|overall|पहली बात|दूसरी बात|आखिर में|अंत में", text, re.I))
    has_view = bool(re.search(r"i think|i believe|in my opinion|मेरे विचार से|मुझे लगता है|मेरी राय", text, re.I))

    if not count:
        score = 0
    else:
        score = 48 + min(15, max(0, count - 15) * 0.35) + min(12, unique_ratio * 0.12)
        score += 8 if has_view else 0
        score += 7 if has_reason else 0
        score += 7 if has_example else 0
        score += 5 if has_structure else 0
        score -= min(25, filler_count * 3)
        if count < 8:
            score -= 18
        score = max(0, min(100, round(score)))

    if language == "hi":
        strengths = []
        improvements = []
        if count >= 25:
            strengths.append("आपने अपने विचार को विस्तार से समझाने की कोशिश की।")
        else:
            improvements.append("अपने जवाब को थोड़ा और विस्तार दें और एक कारण जोड़ें।")
        if has_view:
            strengths.append("आपने अपना नज़रिया स्पष्ट किया।")
        else:
            improvements.append("शुरुआत में अपना मुख्य विचार साफ़ बताएं — 'मुझे लगता है कि…'।")
        if has_reason:
            strengths.append("आपने अपने विचार के पीछे कारण दिया।")
        else:
            improvements.append("अपने विचार के साथ 'क्योंकि…' जोड़कर कारण समझाएं।")
        if has_example:
            strengths.append("उदाहरण से आपका जवाब अधिक ठोस बना।")
        else:
            improvements.append("एक छोटा, वास्तविक उदाहरण जोड़ें ताकि बात आसानी से समझ आए।")
        if filler_count:
            improvements.append("बार-बार आने वाले भराव शब्दों की जगह एक छोटा विराम लें।")
        else:
            strengths.append("ट्रांसक्रिप्ट में चुने गए सामान्य भराव शब्द बार-बार नहीं दिखे।")
        next_tip = "अगली बार: विचार → कारण → उदाहरण → निष्कर्ष के क्रम में बोलें।"
        summary = "अच्छी शुरुआत! सुझाव पढ़ें और इसी विषय पर एक बार फिर कोशिश करें।" if count else "इस रिकॉर्डिंग में स्पष्ट शब्द नहीं मिले। शांत जगह पर दोबारा रिकॉर्ड करें।"
        scope = "यह फीडबैक ट्रांसक्रिप्ट और रिकॉर्डिंग की अवधि पर आधारित है। उच्चारण, आवाज़ का उतार-चढ़ाव या आत्मविश्वास का ध्वनिक मूल्यांकन नहीं किया गया है।"
    else:
        strengths = []
        improvements = []
        if count >= 25:
            strengths.append("You developed your response instead of stopping after one or two sentences.")
        else:
            improvements.append("Extend your answer with one clear reason and a concrete example.")
        if has_view:
            strengths.append("You made your point of view clear.")
        else:
            improvements.append("Open with your main point: 'I think…' or 'My view is…'.")
        if has_reason:
            strengths.append("You explained the reasoning behind your view.")
        else:
            improvements.append("Add a 'because…' sentence to explain why you think this.")
        if has_example:
            strengths.append("You used an example to make your point more concrete.")
        else:
            improvements.append("Add one specific example to help the listener picture your idea.")
        if filler_count:
            improvements.append("Replace repeated filler words with a short pause. A pause is better than filling every silence.")
        else:
            strengths.append("The transcript did not show frequent common English filler words.")
        next_tip = "Try this structure next time: point → reason → example → takeaway."
        summary = "A useful first attempt. Review the suggestions, then try the prompt once more." if count else "We could not find enough speech. Try again in a quieter place."
        scope = "This feedback uses your transcript and recording duration. It does not score pronunciation, accent, vocal confidence or acoustic delivery."

    if not strengths:
        strengths = ["You completed the attempt. Showing up and practising is the first step."]
    if not improvements:
        improvements = ["Keep this structure and make your next response even more specific."]
    return {
        "score": score,
        "summary": summary,
        "metrics": {"word_count": count, "words_per_minute": wpm, "filler_count": filler_count, "vocabulary_variety_percent": unique_ratio},
        "strengths": strengths[:4],
        "improvements": improvements[:4],
        "next_tip": next_tip,
        "assessment_scope": scope,
        "language": language,
        "prompt": prompt,
    }



def improve_feedback_with_105b(transcript: str, duration: float, language: str, prompt: str, baseline: dict, activity: str = "daily-yap") -> dict:
    """Use Sarvam 105B for grounded language coaching; retain deterministic metrics."""
    client = SarvamAI(api_subscription_key=SARVAM_API_KEY)
    language_name = "Hindi" if language == "hi" else "English"
    system = (
        "You are Yaply, a kind but honest communication-skills coach. "
        "Evaluate only what can be supported by the transcript. Never claim to assess accent, "
        "pronunciation, confidence, intonation, emotion or vocal delivery from text. "
        "Do not invent transcript quotes. Return valid JSON only with keys: score (integer 0-100), "
        "summary (string), strengths (array of 1-3 specific strings), improvements (array of 1-4 "
        "specific actionable strings), grammar_corrections (array of objects with original, correction, explanation), "
        "better_response (string), next_tip (one practical sentence). "
        f"Write all feedback in {language_name}. Be specific, encouraging, and concise."
    )
    user = {
        "activity": activity,
        "exercise_prompt": prompt,
        "transcript": transcript[:5000],
        "duration_seconds": round(duration),
        "baseline_metrics": baseline.get("metrics", {}),
        "instruction": "Assess clarity, structure, relevance, reasoning, examples, concision, grammar and repeated filler words. Quote only exact transcript spans for grammar corrections. Provide a natural improved version preserving the speaker intent. Give actionable corrections."
    }
    response = client.chat.completions_v2(
        model="sarvam-105b",
        messages=[{"role": "system", "content": system}, {"role": "user", "content": json.dumps(user, ensure_ascii=False)}],
        temperature=0.2,
        max_tokens=900,
        reasoning_effort=None,
    )
    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("Sarvam 105B returned an empty coaching response.")
    match = re.search(r"\{.*\}", content, re.S)
    parsed = json.loads(match.group(0) if match else content)
    score = max(0, min(100, int(parsed.get("score", baseline["score"]))))
    strengths = [str(x).strip() for x in parsed.get("strengths", []) if str(x).strip()][:4]
    improvements = [str(x).strip() for x in parsed.get("improvements", []) if str(x).strip()][:4]
    raw_corrections = parsed.get("grammar_corrections", [])
    corrections = []
    if isinstance(raw_corrections, list):
        for item in raw_corrections[:8]:
            if isinstance(item, dict) and item.get("original") and item.get("correction"):
                corrections.append({
                    "original": str(item["original"])[:300],
                    "correction": str(item["correction"])[:300],
                    "explanation": str(item.get("explanation") or "")[:500],
                })
    baseline.update({
        "score": score,
        "summary": str(parsed.get("summary") or baseline["summary"])[:500],
        "strengths": strengths or baseline["strengths"],
        "improvements": improvements or baseline["improvements"],
        "next_tip": str(parsed.get("next_tip") or baseline["next_tip"])[:500],
        "grammar_corrections": corrections,
        "better_response": str(parsed.get("better_response") or "")[:2500],
        "feedback_source": "sarvam-105b",
    })
    return baseline


def generate_bulbul_audio(text: str, language: str) -> str:
    client = SarvamAI(api_subscription_key=SARVAM_API_KEY)
    language_code = "hi-IN" if language == "hi" else "en-IN"
    speaker = "kavya_hi_conversational" if language == "hi" else "simran_en_customer"
    response = client.text_to_speech.convert(
        text=text[:2500],
        model="bulbul:v4-flash",
        language_code=language_code,
        speaker=speaker,
    )
    if not response.audios:
        raise RuntimeError("Bulbul did not return audio.")
    return response.audios[0]


def compare_reading(reference_text: str, transcript: str, language: str) -> dict:
    """Recognition-based reading alignment; not phonetic/acoustic pronunciation scoring."""
    import difflib
    def words(value: str) -> list[str]:
        return re.findall(r"[\w’']+", value.casefold(), flags=re.UNICODE)
    expected = words(reference_text)
    spoken = words(transcript)
    matcher = difflib.SequenceMatcher(a=expected, b=spoken, autojunk=False)
    matched, missed, extra = [], [], []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal": matched.extend(expected[i1:i2])
        elif tag in {"replace", "delete"}: missed.extend(expected[i1:i2])
        if tag in {"replace", "insert"}: extra.extend(spoken[j1:j2])
    accuracy = round(100 * len(matched) / max(1, len(expected)))
    return {
        "reference_word_count": len(expected),
        "recognized_word_count": len(matched),
        "accuracy_percent": accuracy,
        "missed_words": missed[:20],
        "different_or_extra_words": extra[:20],
        "assessment_scope": "This is a speech-recognition comparison against the reference text. It can flag words Saaras did not recognize as expected, but it is not a phoneme-level or acoustic pronunciation score."
    }


class TopicRequest(BaseModel):
    language: str = Field(pattern="^(en|hi)$")
    activity: str = Field(pattern="^(daily-yap|lets-discuss)$")


_TOPIC_CACHE: dict[str, tuple[float, list[str], str]] = {}


def generate_topic_batch(language: str, activity: str) -> tuple[list[str], str]:
    """Generate a small rolling batch of age-neutral, discussion-friendly prompts."""
    key = f"{language}:{activity}"
    cached = _TOPIC_CACHE.get(key)
    if cached and time.time() - cached[0] < 900:
        return cached[1], cached[2]
    fallback = {
        "en": [
            "What is one small change that could make your neighbourhood better? Explain why.",
            "Should people learn how to manage money at school? Give an example.",
            "Describe a time when listening carefully could solve a misunderstanding.",
            "If you could improve one everyday service, what would you change and why?",
        ],
        "hi": [
            "आपके इलाके को बेहतर बनाने के लिए कौन-सा छोटा बदलाव किया जा सकता है? कारण बताइए।",
            "क्या स्कूल में पैसों का सही उपयोग करना सिखाना चाहिए? उदाहरण दीजिए।",
            "किसी गलतफहमी को दूर करने में ध्यान से सुनना कैसे मदद कर सकता है?",
            "अगर आप रोज़मर्रा की किसी सेवा को बेहतर बना सकें, तो क्या बदलेंगे और क्यों?",
        ],
    }[language]
    if not SARVAM_API_KEY or not SARVAM_ENABLE_105B:
        _TOPIC_CACHE[key] = (time.time(), fallback, "fallback")
        return fallback, "fallback"
    try:
        client = SarvamAI(api_subscription_key=SARVAM_API_KEY)
        language_name = "Hindi" if language == "hi" else "English"
        exercise = "one-minute speaking" if activity == "daily-yap" else "opinion and discussion"
        response = client.chat.completions_v2(
            model="sarvam-105b",
            messages=[
                {"role": "system", "content": f"Create exactly 4 original, inclusive, everyday {exercise} prompts in {language_name}. Each prompt should invite a clear opinion, reason, and example. Avoid politics, sensitive personal disclosures, and specialist knowledge. Return a JSON array of 4 strings only."},
                {"role": "user", "content": "Create a fresh set of prompts. Do not repeat generic prompts about favourite food or hobbies."},
            ],
            temperature=0.7,
            max_tokens=450,
            reasoning_effort=None,
        )
        content = response.choices[0].message.content or ""
        match = re.search(r"\[.*\]", content, re.S)
        values = json.loads(match.group(0) if match else content)
        topics = [str(x).strip()[:350] for x in values if str(x).strip()][:4]
        if len(topics) < 3:
            raise ValueError("The topic model returned too few prompts.")
        _TOPIC_CACHE[key] = (time.time(), topics, "sarvam-105b")
        return topics, "sarvam-105b"
    except Exception as exc:
        print(f"[Topic generation] Falling back to built-in prompts: {type(exc).__name__}")
        _TOPIC_CACHE[key] = (time.time(), fallback, "fallback")
        return fallback, "fallback"


@app.post("/api/topics")
async def get_topics(payload: TopicRequest, authorization: Optional[str] = Header(default=None)):
    await verify_supabase_token(authorization)
    topics, source = await run_in_threadpool(generate_topic_batch, payload.language, payload.activity)
    return {"topics": topics, "source": source}


class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language: str = Field(pattern="^(en|hi)$")


def transcribe_file(path: str, language: str) -> str:
    if not SARVAM_API_KEY:
        raise RuntimeError("SARVAM_API_KEY is missing. Add it to backend/.env and restart the API.")
    client = SarvamAI(api_subscription_key=SARVAM_API_KEY)
    with tempfile.TemporaryDirectory(prefix="yaply-saaras-") as output_dir:
        job = client.speech_to_text_job.create_job(model=SARVAM_MODEL, mode="verbatim", language_code="hi-IN" if language == "hi" else "en-IN")
        job.upload_files(file_paths=[path])
        job.start()
        job.wait_until_complete()
        job.download_outputs(output_dir=output_dir)
        outputs = sorted(Path(output_dir).glob("*.json"))
        if not outputs:
            raise RuntimeError("Saaras finished without returning a transcript.")
        payload = json.loads(outputs[0].read_text(encoding="utf-8"))
        transcript = str(payload.get("transcript") or "").strip()
        if not transcript:
            raise RuntimeError("No speech was detected. Please record again.")
        return transcript


@app.get("/")
def root():
    return {"name": "Yaply API", "version": "0.5.0", "status": "ok"}


@app.get("/health")
def health():
    return {"status": "healthy", "sarvam_configured": bool(SARVAM_API_KEY), "supabase_configured": bool(SUPABASE_URL and SUPABASE_ANON_KEY)}


@app.post("/api/transcribe")
async def transcribe(
    audio: UploadFile = File(...),
    duration_seconds: float = Form(...),
    language: str = Form("en"),
    prompt: str = Form(""),
    activity: str = Form("daily-yap"),
    reference_text: str = Form(""),
    authorization: Optional[str] = Header(default=None),
):
    claims = await verify_supabase_token(authorization)
    if duration_seconds <= 0 or duration_seconds > 65:
        raise HTTPException(status_code=400, detail="Recording must be between 1 and 60 seconds.")
    if language not in {"en", "hi"}:
        raise HTTPException(status_code=400, detail="Language must be en or hi.")
    if activity not in {"daily-yap", "read-aloud", "lets-discuss", "pronunciation"}:
        raise HTTPException(status_code=400, detail="Unsupported practice activity.")
    contents = await audio.read()
    if not contents:
        raise HTTPException(status_code=400, detail="The audio recording is empty.")
    if len(contents) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Recording is too large. Keep it under 25 MB.")
    suffix = Path(audio.filename or "recording.webm").suffix.lower()
    if suffix not in {".webm", ".ogg", ".mp4", ".m4a", ".mp3", ".wav", ".aac", ".flac"}:
        suffix = ".webm"
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(prefix="yaply-", suffix=suffix, delete=False) as temp:
            temp.write(contents)
            temp_path = temp.name
        transcript = await run_in_threadpool(transcribe_file, temp_path, language)
        feedback = build_feedback(transcript, duration_seconds, language, prompt)
        feedback["activity"] = activity
        feedback["grammar_corrections"] = []
        feedback["better_response"] = ""
        if reference_text.strip():
            feedback["pronunciation"] = compare_reading(reference_text[:5000], transcript, language)
        if SARVAM_ENABLE_105B:
            try:
                feedback = await run_in_threadpool(improve_feedback_with_105b, transcript, duration_seconds, language, prompt, feedback, activity)
            except Exception:
                feedback["feedback_source"] = "rule-based-fallback"
        return {"transcript": transcript, "feedback": feedback, "user_id": claims["id"]}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Speech transcription failed: {str(exc)}") from exc
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/api/speak")
async def speak_feedback(payload: SpeakRequest, authorization: Optional[str] = Header(default=None)):
    await verify_supabase_token(authorization)
    if not SARVAM_ENABLE_BULBUL:
        raise HTTPException(status_code=503, detail="Bulbul audio feedback is currently disabled.")
    if not SARVAM_API_KEY:
        raise HTTPException(status_code=503, detail="SARVAM_API_KEY is not configured.")
    try:
        audio_base64 = await run_in_threadpool(generate_bulbul_audio, payload.text, payload.language)
        return {"audio_base64": audio_base64, "content_type": "audio/wav"}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Bulbul could not generate speech: {str(exc)}") from exc
