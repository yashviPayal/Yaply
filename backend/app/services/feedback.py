import re
from collections import Counter

FILLER_PATTERNS = {
    "um": r"\bum+\b", "uh": r"\buh+\b", "er": r"\ber+\b", "ah": r"\bah+\b",
    "you know": r"\byou know\b", "I mean": r"\bi mean\b", "basically": r"\bbasically\b",
    "actually": r"\bactually\b", "like": r"\blike\b", "sort of": r"\bsort of\b", "kind of": r"\bkind of\b",
}


def evaluate_transcript(transcript: str, duration_seconds: float, prompt: str) -> dict:
    """Transparent, transcript-only coaching heuristics. Not an acoustic pronunciation evaluator."""
    clean = re.sub(r"\s+", " ", transcript).strip()
    words = re.findall(r"\b[\w']+\b", clean.lower())
    word_count = len(words)
    duration_minutes = max(duration_seconds / 60.0, 0.25)
    words_per_minute = round(word_count / duration_minutes)
    filler_counts = {label: len(re.findall(pattern, clean.lower())) for label, pattern in FILLER_PATTERNS.items()}
    filler_total = sum(filler_counts.values())
    vocabulary_variety = round((len(set(words)) / word_count) * 100) if word_count else 0
    sentence_count = max(1, len(re.findall(r"[.!?]+", clean))) if clean else 0
    has_example = bool(re.search(r"\b(for example|for instance|such as|because)\b", clean, re.I))
    has_structure = bool(re.search(r"\b(first|second|finally|overall|in conclusion|to sum up|my point)\b", clean, re.I))
    has_position = bool(re.search(r"\b(i think|i believe|in my opinion|i feel|my view)\b", clean, re.I))

    if word_count == 0:
        score = 0
    else:
        score = 45
        score += min(15, max(0, word_count - 20) * 0.5)
        score += min(12, vocabulary_variety * 0.12)
        score += 8 if has_position else 0
        score += 8 if has_example else 0
        score += 7 if has_structure else 0
        score -= min(25, filler_total * 3)
        if word_count < 12:
            score -= 15
        score = max(0, min(100, round(score)))

    strengths = []
    improvements = []
    if word_count >= 35:
        strengths.append("You developed your response instead of stopping after one or two sentences.")
    elif word_count > 0:
        improvements.append("Try extending your answer with one reason and one concrete example.")
    if has_position:
        strengths.append("You stated a clear point of view.")
    else:
        improvements.append("Open with your main point: 'I think…' or 'My view is…'.")
    if has_example:
        strengths.append("You supported your idea with reasoning or an example.")
    else:
        improvements.append("Add a specific example to make your point easier to understand.")
    if has_structure:
        strengths.append("You used a signpost that helps listeners follow your ideas.")
    else:
        improvements.append("Use a simple structure: point → reason → example → takeaway.")
    if filler_total:
        top_fillers = sorted(filler_counts.items(), key=lambda item: item[1], reverse=True)
        top_fillers = [name for name, count in top_fillers if count][:3]
        improvements.append(f"Watch repeated filler words such as {', '.join(top_fillers)}. Pause briefly instead of filling every silence.")
    else:
        strengths.append("The transcript did not show frequent common English filler words.")
    if vocabulary_variety and vocabulary_variety < 45:
        improvements.append("Try replacing repeated words with more precise vocabulary where it feels natural.")

    if not strengths:
        strengths.append("You completed the attempt. Showing up and practising is the first step.")
    if not improvements:
        improvements.append("Keep the same structure and make your next response even more specific.")

    return {
        "score": score,
        "summary": "A useful first attempt. Review the suggestions, then try the prompt once more." if word_count else "We could not find enough speech in this recording. Try recording again in a quieter place.",
        "metrics": {
            "word_count": word_count,
            "words_per_minute": words_per_minute,
            "filler_count": filler_total,
            "vocabulary_variety_percent": vocabulary_variety,
            "sentence_count": sentence_count,
        },
        "strengths": strengths[:4],
        "improvements": improvements[:4],
        "next_tip": "Use the point → reason → example → takeaway structure in your next attempt.",
        "assessment_scope": "This feedback is based on the transcript and recording duration. Pronunciation, accent, vocal confidence and acoustic delivery are not scored in this build.",
        "prompt": prompt,
    }
