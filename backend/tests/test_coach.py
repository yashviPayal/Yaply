import json
import unittest

from app.services.ai.coach import analyze_attempt


class FakeProvider:
    def __init__(self, response):
        self.response = response

    def complete_json(self, system_prompt, user_payload, max_tokens=1200):
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


class CoachTests(unittest.TestCase):
    def test_rejects_correction_quote_not_in_transcript(self):
        response = json.dumps({
            "summary": "Clear attempt.",
            "strengths": ["You stated your view."],
            "improvements": ["Add a concrete example."],
            "grammar_corrections": [
                {"original": "I has", "correction": "I have", "explanation": "Agreement"}
            ],
            "better_response": "I think this is useful.",
            "next_tip": "Add one example.",
            "recurring_patterns": [],
        })
        result = analyze_attempt(
            "I think this is useful.", 12, "en", "en", "Discuss it.",
            "daily-yap", provider=FakeProvider(response),
        )
        self.assertEqual(result["grammar_corrections"], [])
        self.assertEqual(result["feedback_source"], "sarvam-105b")

    def test_recurring_pattern_requires_two_distinct_attempts(self):
        response = json.dumps({
            "summary": "Good.",
            "strengths": ["Clear."],
            "improvements": ["Add detail."],
            "grammar_corrections": [],
            "better_response": "",
            "next_tip": "Give one example.",
            "recurring_patterns": [
                {"pattern": "Repeated opening", "evidence": "I think", "status": "recurring"}
            ],
        })
        history = [
            {"transcript": "I think the first option is good."},
            {"transcript": "I think we should consider it."},
        ]
        result = analyze_attempt(
            "I think this is useful.", 12, "en", "en", "Discuss it.",
            "daily-yap", history_context=history, provider=FakeProvider(response),
        )
        self.assertEqual(len(result["recurring_patterns"]), 1)

    def test_duplicate_history_row_does_not_count_as_two_attempts(self):
        response = json.dumps({
            "summary": "Good.", "strengths": ["Clear."],
            "improvements": ["Add detail."], "grammar_corrections": [],
            "better_response": "", "next_tip": "Give one example.",
            "recurring_patterns": [
                {"pattern": "Repeated opening", "evidence": "I think", "status": "recurring"}
            ],
        })
        row = {
            "activity": "daily-yap", "transcript": "I think this is useful.",
            "created_at": "2026-12-28T10:00:00Z",
        }
        result = analyze_attempt(
            "Today I found another option.", 12, "en", "en", "Discuss it.",
            "daily-yap", history_context=[row, dict(row)], provider=FakeProvider(response),
        )
        self.assertEqual(result["recurring_patterns"], [])

    def test_same_evidence_in_two_timestamped_attempts_counts_as_recurring(self):
        response = json.dumps({
            "summary": "Good.", "strengths": ["Clear."],
            "improvements": ["Add detail."], "grammar_corrections": [],
            "better_response": "", "next_tip": "Give one example.",
            "recurring_patterns": [
                {"pattern": "Repeated opening", "evidence": "I think", "status": "recurring"}
            ],
        })
        history = [
            {"activity": "daily-yap", "transcript": "I think this is useful.", "created_at": "2026-12-27T10:00:00Z"},
            {"activity": "daily-yap", "transcript": "I think we should consider it.", "created_at": "2026-12-28T10:00:00Z"},
        ]
        result = analyze_attempt(
            "This is my current response.", 12, "en", "en", "Discuss it.",
            "daily-yap", history_context=history, provider=FakeProvider(response),
        )
        self.assertEqual(len(result["recurring_patterns"]), 1)

    def test_provider_failure_keeps_fallback(self):
        result = analyze_attempt(
            "I think this is useful.", 12, "en", "en", "Discuss it.",
            "daily-yap", provider=FakeProvider(RuntimeError("offline")),
        )
        self.assertEqual(result["feedback_source"], "rule-based-fallback")
        self.assertGreater(result["metrics"]["word_count"], 0)


if __name__ == "__main__":
    unittest.main()
