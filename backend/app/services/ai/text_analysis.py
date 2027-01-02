"""Deterministic transcript metrics and recognition-based text alignment."""
import difflib
import re
from collections import Counter

EN_FILLERS = {
    "um": r"\bum+\b", "uh": r"\buh+\b", "you know": r"\byou know\b",
    "i mean": r"\bi mean\b", "basically": r"\bbasically\b",
    "actually": r"\bactually\b",
    "kind of": r"\bkind of\b", "sort of": r"\bsort of\b",
}
HI_FILLERS = {
    "मतलब": r"मतलब", "यानी": r"यानी", "हम्म": r"हम्म",
    "देखिए": r"देखिए",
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

    # Make the deterministic fallback refer to words the user actually said.
    if count and activity in {"daily-yap", "lets-discuss"}:
        excerpt = clean[:100].strip()
        quoted = f'“{excerpt}”'
        improvements = []
        if not has_position:
            improvements.append(
                f'Your response starts with {quoted}. State your answer to the question directly before adding background.'
                if language == "en" else
                f'आपका जवाब {quoted} से शुरू होता है। आगे बढ़ने से पहले सवाल का सीधा उत्तर एक वाक्य में दें।'
            )
        if not has_reason:
            improvements.append(
                f'You said {quoted}. Add the specific reason that connects this point to your conclusion.'
                if language == "en" else
                f'आपने {quoted} कहा। इसके साथ वह खास कारण जोड़ें जो आपकी बात को निष्कर्ष से जोड़ता है।'
            )
        if not has_example:
            improvements.append(
                f'You said {quoted}. Add one concrete situation that demonstrates this point.'
                if language == "en" else
                f'आपने {quoted} कहा। इस बात को दिखाने वाली एक ठोस स्थिति या उदाहरण जोड़ें।'
            )
        if filler_total:
            improvements.append(
                f'The transcript contains {filler_total} detected filler word(s). Try pausing briefly instead of using them.'
                if language == "en" else
                f'ट्रांसक्रिप्ट में {filler_total} बार भराव शब्द मिले। उनकी जगह छोटा विराम लेने की कोशिश करें।'
            )

    if count and activity in {"daily-yap", "lets-discuss"}:
        if language == "en":
            summary = f"Your transcript contains {count} words across {sentence_count} sentence(s). The suggestions below are based on this response."
        else:
            summary = f"आपकी ट्रांसक्रिप्ट में {count} शब्द और {sentence_count} वाक्य हैं। नीचे के सुझाव इसी जवाब पर आधारित हैं।"
        if improvements:
            next_tip = improvements[0]

    # Transparent transcript-only practice indicator. This is a heuristic,
    # not a validated measure of communication ability or speaking quality.
    if count == 0:
        score_parts = {
            "word_volume": 0, "vocabulary_variety": 0,
            "sentence_structure": 0, "reasoning_signal": 0,
            "example_signal": 0, "filler_penalty": 0,
        }
    else:
        score_parts = {
            "word_volume": round(min(25, count / 60 * 25)),
            "vocabulary_variety": round(min(20, variety / 70 * 20)),
            "sentence_structure": round(min(15, sentence_count / 4 * 15)),
            "reasoning_signal": 20 if has_reason else 0,
            "example_signal": 20 if has_example else 0,
            "filler_penalty": -min(10, filler_total * 2),
        }
    score = max(0, min(100, sum(score_parts.values())))
    if not strengths:
        strengths = (
            [f"Your response contains {count} recognised words." if language == "en" else f"आपके जवाब में {count} पहचाने गए शब्द हैं।"]
            if count else ["No words were recognised in this recording." if language == "en" else "इस रिकॉर्डिंग में कोई शब्द पहचाना नहीं गया।"]
        )
    if not improvements:
        improvements = [
            "No issue was detected by the available transcript checks. Treat this as a limited automated assessment, not proof that the response was perfect."
            if language == "en" else
            "उपलब्ध ट्रांसक्रिप्ट जाँच में कोई स्पष्ट समस्या नहीं मिली। इसे सीमित स्वचालित आकलन मानें, पूर्णता का प्रमाण नहीं।"
        ]
    return {
        "score": score,
        "score_label": "transcript_practice_indicator",
        "score_breakdown": {
            "method": "heuristic_from_transcript",
            "is_validated_communication_score": False,
            "maximum": 100,
            "components": score_parts,
            "formula": "word volume (0-25) + vocabulary variety (0-20) + sentence structure (0-15) + reasoning signal (0 or 20) + example signal (0 or 20) - filler penalty (0 to 10)",
            "note": "Calculated from transcript text only. It does not measure pronunciation, confidence, vocal delivery or overall communication ability.",
        },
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
        "matched_word_count": len(matched),
        "match_method": "sequence_alignment",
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
