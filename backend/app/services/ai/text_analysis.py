"""Deterministic transcript metrics and recognition-based text alignment."""
import difflib
import re
from collections import Counter

EN_FILLERS = {
    "um": r"\bum+\b", "uh": r"\buh+\b", "you know": r"\byou know\b",
    "i mean": r"\bi mean\b", "basically": r"\bbasically\b",
    "actually": r"\bactually\b", "like": r"\blike\b",
    "kind of": r"\bkind of\b", "sort of": r"\bsort of\b",
}
HI_FILLERS = {
    "मतलब": r"मतलब", "यानी": r"यानी", "हम्म": r"हम्म",
    "वो": r"वो", "देखिए": r"देखिए",
}

def tokenize(text: str) -> list[str]:
    # Unicode-aware tokens; keeps Devanagari and Latin text.
    return re.findall(r"[\w\u0900-\u0963\u0966-\u097F’']+", text.casefold(), flags=re.UNICODE)

def baseline_feedback(transcript: str, duration: float, language: str, prompt: str, activity: str) -> dict:
    clean = re.sub(r"\s+", " ", transcript).strip()
    words = tokenize(clean)
    count = len(words)
    safe_duration = max(float(duration), 1.0)
    wpm = round(count * 60 / safe_duration)
    patterns = HI_FILLERS if language == "hi" else EN_FILLERS
    filler_counts = {name: len(re.findall(pattern, clean, flags=re.I)) for name, pattern in patterns.items()}
    filler_total = sum(filler_counts.values())
    variety = round(len(set(words)) * 100 / count) if count else 0
    sentence_count = len(re.findall(r"[.!?।]+", clean)) if clean else 0

    if language == "hi":
        has_position = bool(re.search(r"मुझे लगता है|मेरी राय|मेरे विचार से|मेरे हिसाब से", clean))
        has_reason = bool(re.search(r"क्योंकि|इसलिए|इसका कारण", clean))
        has_example = bool(re.search(r"उदाहरण|जैसे कि|मिसाल", clean))
        has_structure = bool(re.search(r"पहली बात|दूसरी बात|अंत में|आखिर में", clean))
        strengths, improvements = [], []
        if has_position: strengths.append("आपने अपना नज़रिया स्पष्ट किया।")
        else: improvements.append("शुरुआत में अपना मुख्य विचार एक साफ़ वाक्य में बताएं।")
        if has_reason: strengths.append("आपने अपने विचार के पीछे कारण दिया।")
        else: improvements.append("अपने विचार के साथ एक कारण जोड़ें—आप ऐसा क्यों सोचते हैं?")
        if has_example: strengths.append("आपने उदाहरण से अपनी बात को ठोस बनाया।")
        else: improvements.append("एक छोटा, वास्तविक उदाहरण जोड़ें।")
        if filler_total: improvements.append("बार-बार आने वाले भराव शब्दों की जगह छोटा विराम लेने की कोशिश करें।")
        summary = "आपने अभ्यास पूरा किया। नीचे दिए गए सुझावों में से एक पर अगली बार ध्यान दें।"
        next_tip = "अगली बार अपना विचार, कारण और एक उदाहरण क्रम से रखें।"
        scope = "यह विश्लेषण ट्रांसक्रिप्ट पर आधारित है; आवाज़, उच्चारण या आत्मविश्वास का ध्वनिक मूल्यांकन नहीं है।"
    else:
        has_position = bool(re.search(r"\bi think\b|\bi believe\b|\bin my opinion\b|\bmy view\b", clean, re.I))
        has_reason = bool(re.search(r"\bbecause\b|\bsince\b|\bthe reason\b", clean, re.I))
        has_example = bool(re.search(r"\bfor example\b|\bfor instance\b|\bsuch as\b", clean, re.I))
        has_structure = bool(re.search(r"\bfirst\b|\bsecond\b|\bfinally\b|\bin conclusion\b|\boverall\b", clean, re.I))
        strengths, improvements = [], []
        if has_position: strengths.append("You stated a point of view.")
        else: improvements.append("Open with your main point in one clear sentence.")
        if has_reason: strengths.append("You gave a reason for your view.")
        else: improvements.append("Add a reason that explains why you hold this view.")
        if has_example: strengths.append("You used an example to make the point more concrete.")
        else: improvements.append("Add one specific example rather than a general claim.")
        if filler_total: improvements.append("Replace repeated filler words with a short pause.")
        summary = "You completed the practice. Use the specific suggestions below to shape your next attempt."
        next_tip = "Try: main point → reason → one example → takeaway."
        scope = "This analysis is transcript-based; it does not assess voice, accent, pronunciation or confidence acoustically."

    if count == 0:
        score = 0
    else:
        # A transparent practice indicator, not a validated communication score.
        score = 40 + min(20, count * 0.35) + min(10, variety * 0.1)
        score += 7 if has_position else 0
        score += 7 if has_reason else 0
        score += 6 if has_example else 0
        score -= min(15, filler_total * 2)
        score = max(0, min(90, round(score)))
    if not strengths:
        strengths = ["You completed a practice attempt."]
    if not improvements:
        improvements = ["Keep the same clarity and make your next example more specific."]
    return {
        "score": score,
        "score_label": "practice_indicator_not_validated",
        "summary": summary,
        "metrics": {
            "word_count": count, "words_per_minute": wpm,
            "filler_count": filler_total, "vocabulary_variety_percent": variety,
            "sentence_count": sentence_count,
        },
        "strengths": strengths[:4], "improvements": improvements[:4],
        "next_tip": next_tip, "assessment_scope": scope,
        "language": language, "prompt": prompt, "activity": activity,
        "grammar_corrections": [], "better_response": "",
        "recurring_patterns": [],
    }

def compare_reading(reference_text: str, transcript: str) -> dict:
    expected, spoken = tokenize(reference_text), tokenize(transcript)
    if not expected:
        return {
            "reference_word_count": 0, "recognized_word_count": 0,
            "accuracy_percent": 0, "missed_words": [],
            "different_or_extra_words": [],
            "assessment_scope": "No reference text was supplied, so no word comparison was calculated.",
        }
    matcher = difflib.SequenceMatcher(a=expected, b=spoken, autojunk=False)
    matched, missed, extra = [], [], []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            matched.extend(expected[i1:i2])
        elif tag in {"replace", "delete"}:
            missed.extend(expected[i1:i2])
        if tag in {"replace", "insert"}:
            extra.extend(spoken[j1:j2])
    return {
        "reference_word_count": len(expected),
        "recognized_word_count": len(matched),
        "accuracy_percent": round(100 * len(matched) / len(expected)),
        "missed_words": missed[:30],
        "different_or_extra_words": extra[:30],
        "assessment_scope": "Recognition-based comparison with the reference text. It is not phoneme-level or acoustic pronunciation scoring.",
    }

def compact_history(items: list[dict] | None, limit: int = 8) -> list[dict]:
    result = []
    for item in (items or [])[-limit:]:
        if not isinstance(item, dict):
            continue
        transcript = str(item.get("transcript") or "").strip()
        if not transcript:
            continue
        result.append({
            "activity": str(item.get("activity") or "practice")[:40],
            "transcript": transcript[:1200],
            "created_at": str(item.get("created_at") or "")[:40],
        })
    return result
