"""Topic generation with short in-process cache and deterministic fallback."""
import hashlib
import json
import time
from .config import ENABLE_LLM
from .sarvam_provider import SarvamProvider
from .coach import _extract_json

_CACHE: dict[str, tuple[float, list[dict]]] = {}
_TTL_SECONDS = 900

_FALLBACK = {
    "en": [
        {"title": "A small habit worth keeping", "context": "Describe one habit that genuinely helps your day.", "goal": "clarity"},
        {"title": "A decision you learned from", "context": "Explain a decision and what changed afterwards.", "goal": "storytelling"},
        {"title": "Should convenience always win?", "context": "Take a position and support it with a real example.", "goal": "reasoning"},
        {"title": "Teach a simple skill", "context": "Explain something useful to a beginner, step by step.", "goal": "explanation"},
    ],
    "hi": [
        {"title": "एक छोटी आदत जो काम आती है", "context": "ऐसी आदत बताइए जो आपके दिन को बेहतर बनाती है।", "goal": "clarity"},
        {"title": "एक फैसला जिससे आपने सीखा", "context": "उस फैसले और उससे मिली सीख के बारे में बताइए।", "goal": "storytelling"},
        {"title": "क्या सुविधा हमेशा बेहतर होती है?", "context": "अपनी राय दीजिए और एक वास्तविक उदाहरण जोड़िए।", "goal": "reasoning"},
        {"title": "किसी आसान कौशल को सिखाइए", "context": "किसी शुरुआती व्यक्ति को चरण-दर-चरण समझाइए।", "goal": "explanation"},
    ],
}

def generate_topics(language: str, interests: list[str] | None = None, difficulty: str = "adaptive", provider=None, goals: list[str] | None = None) -> list[dict]:
    if language not in {"en", "hi"}:
        raise ValueError("Unsupported language.")
    clean_interests = [str(x).strip()[:60] for x in (interests or []) if str(x).strip()][:8]
    clean_goals = [str(x).strip()[:60] for x in (goals or []) if str(x).strip()][:8]
    key = hashlib.sha256(json.dumps([language, clean_interests, clean_goals, difficulty], ensure_ascii=False).encode("utf-8")).hexdigest()
    now = time.monotonic()
    cached = _CACHE.get(key)
    if cached and now - cached[0] < _TTL_SECONDS:
        return cached[1]
    result = _FALLBACK[language]
    if ENABLE_LLM:
        try:
            active_provider = provider or SarvamProvider()
            system = (
                "Generate four varied communication practice topics. Return JSON only: "
                '{"topics":[{"title":"...","context":"...","goal":"clarity|reasoning|storytelling|explanation|persuasion"}]}. '
                "Topics must be safe, inclusive, practical, non-repetitive and suitable for a broad audience. "
                "Do not request private, traumatic, political or sensitive personal disclosures. "
                "Use the requested language naturally. Context should invite a 45-60 second response."
            )
            raw = active_provider.complete_json(system, {
                "language": "Hindi" if language == "hi" else "English",
                "interests": clean_interests, "communication_goals": clean_goals, "difficulty": difficulty,
            }, max_tokens=650)
            parsed = _extract_json(raw)
            candidates = parsed.get("topics")
            valid = []
            if isinstance(candidates, list):
                for item in candidates:
                    if isinstance(item, dict):
                        title = str(item.get("title") or "").strip()
                        context = str(item.get("context") or "").strip()
                        goal = str(item.get("goal") or "clarity").strip()
                        if title and context:
                            valid.append({"title": title[:100], "context": context[:260], "goal": goal[:40]})
            if len(valid) >= 3:
                result = valid[:4]
        except Exception:
            pass
    if len(_CACHE) >= 128:
        oldest_key = min(_CACHE, key=lambda item: _CACHE[item][0])
        _CACHE.pop(oldest_key, None)
    _CACHE[key] = (now, result)
    return result
