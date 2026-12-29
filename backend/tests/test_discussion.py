import json
import unittest
from unittest.mock import patch

from app.services.ai.discussion import evaluate_discussion_response


class FakeProvider:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def complete_json(self, system_prompt, user_payload, max_tokens=1200):
        self.calls.append((system_prompt, user_payload, max_tokens))
        if isinstance(self.payload, Exception):
            raise self.payload
        return json.dumps(self.payload, ensure_ascii=False)


class DiscussionRelevanceTests(unittest.TestCase):
    def test_relevant_answer_is_accepted_even_if_short(self):
        provider = FakeProvider({
            "relevant": True,
            "reply": "What makes that example convincing?",
            "stage": "continue",
            "coach_focus": "Give a reason.",
        })
        with patch("app.services.ai.discussion.ENABLE_LLM", True):
            result = evaluate_discussion_response(
                "Should students learn practical skills?", "Yes, because internships teach real work.",
                [], "en", "en", provider=provider,
            )
        self.assertTrue(result["relevant"])
        self.assertTrue(result["relevance_available"])
        self.assertEqual(result["stage"], "continue")
        self.assertEqual(provider.calls[0][1]["latest_user_response"], "Yes, because internships teach real work.")

    def test_unrelated_answer_gets_gentle_redirect(self):
        provider = FakeProvider({
            "relevant": False,
            "reply": "Let's return to practical skills. Which one should students learn first?",
            "stage": "redirect",
            "coach_focus": "Stay on the question.",
        })
        with patch("app.services.ai.discussion.ENABLE_LLM", True):
            result = evaluate_discussion_response(
                "Should students learn practical skills?", "My favourite food is pizza.",
                [], "en", "en", provider=provider,
            )
        self.assertFalse(result["relevant"])
        self.assertEqual(result["stage"], "redirect")
        self.assertIn("return", result["reply"].lower())

    def test_provider_failure_marks_relevance_unknown(self):
        with patch("app.services.ai.discussion.ENABLE_LLM", True):
            result = evaluate_discussion_response(
                "Should students learn practical skills?", "Yes, internships help.",
                [], "en", "en", provider=FakeProvider(RuntimeError("offline")),
            )
        self.assertIsNone(result["relevant"])
        self.assertFalse(result["relevance_available"])
        self.assertTrue(result["fallback"])

    def test_rejects_empty_transcript(self):
        with self.assertRaises(ValueError):
            evaluate_discussion_response("Topic", "  ", [], "en", "en")


if __name__ == "__main__":
    unittest.main()
