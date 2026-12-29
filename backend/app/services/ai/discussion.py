"""Stateless multi-turn discussion partner. Client sends only the current session turns."""
from .config import ENABLE_LLM
from .sarvam_provider import SarvamProvider
from .coach import _extract_json

def next_discussion_turn(prompt: str, turns: list[dict], language: str, interface_language: str, provider=None) -> dict:
    if language not in {"en", "hi"} or interface_language not in {"en", "hi"}:
        raise ValueError("Unsupported language.")
    safe_turns = []
    for turn in turns[-8:]:
        if isinstance(turn, dict):
            role = turn.get("role")
            content = str(turn.get("content") or "").strip()
            if role in {"assistant", "user"} and content:
                safe_turns.append({"role": role, "content": content[:1200]})
    if not ENABLE_LLM:
        return {
            "reply": "Could you give one specific example that supports your point?" if language == "en" else "क्या आप अपनी बात के समर्थन में एक ठोस उदाहरण दे सकते हैं?",
            "stage": "probe", "done": False, "fallback": True,
        }
    try:
        active_provider = provider or SarvamProvider()
        system = (
            "You are Yaply's thoughtful discussion partner, not an examiner. "
            "Ask one concise follow-up at a time. Adapt to the user's previous answer. "
            "If the answer is vague, ask for a concrete example; if unsupported, ask what evidence "
            "or reasoning supports it; sometimes introduce a fair alternative perspective. "
            "Do not ask the same question twice. Keep the conversation safe and non-invasive. "
            "Never request sensitive personal disclosures. Use practice language for the reply. "
            "Return JSON only with reply (string), stage (probe|challenge|counterpoint|wrap_up), "
            "done (boolean), and coach_focus (short string)."
        )
        parsed = _extract_json(active_provider.complete_json(system, {
            "opening_prompt": prompt[:1000], "turns": safe_turns,
            "practice_language": language, "interface_language": interface_language,
        }, max_tokens=500))
        reply = parsed.get("reply")
        if not isinstance(reply, str) or not reply.strip():
            raise ValueError("Missing discussion reply.")
        stage = parsed.get("stage")
        if stage not in {"probe", "challenge", "counterpoint", "wrap_up"}:
            stage = "probe"
        return {
            "reply": reply.strip()[:500], "stage": stage,
            "done": bool(parsed.get("done", False)),
            "coach_focus": str(parsed.get("coach_focus") or "")[:180],
            "fallback": False,
        }
    except Exception:
        return {
            "reply": "Could you give one specific example that supports your point?" if language == "en" else "क्या आप अपनी बात के समर्थन में एक ठोस उदाहरण दे सकते हैं?",
            "stage": "probe", "done": False, "fallback": True,
        }
