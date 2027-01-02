import unittest

from app.services.ai.text_analysis import baseline_feedback, compare_reading, compact_history, tokenize


class TextAnalysisTests(unittest.TestCase):
    def test_unicode_tokenization_keeps_devanagari(self):
        self.assertEqual(tokenize("नमस्ते दुनिया!"), ["नमस्ते", "दुनिया"])

    def test_empty_transcript_has_zero_score(self):
        result = baseline_feedback("", 10, "en", "Prompt", "daily-yap")
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["metrics"]["word_count"], 0)

    def test_metrics_are_bounded(self):
        result = baseline_feedback("I think this works because here is one example.", 20, "en", "Prompt", "daily-yap")
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)
        self.assertGreater(result["metrics"]["words_per_minute"], 0)
        self.assertEqual(result["score_breakdown"]["method"], "heuristic_from_transcript")
        self.assertFalse(result["score_breakdown"]["is_validated_communication_score"])
        self.assertEqual(result["score"], sum(result["score_breakdown"]["components"].values()))

    def test_reading_alignment(self):
        result = compare_reading("The quick brown fox", "The brown fox jumps")
        self.assertEqual(result["reference_word_count"], 4)
        self.assertEqual(result["recognized_word_count"], 3)
        self.assertEqual(result["accuracy_percent"], 75)
        self.assertIn("quick", result["missed_words"])
        self.assertIn("jumps", result["different_or_extra_words"])

    def test_empty_reference_is_not_division_error(self):
        result = compare_reading("", "some words")
        self.assertEqual(result["accuracy_percent"], 0)

    def test_history_is_bounded_and_sanitized(self):
        rows = [{"transcript": f"sentence {i}", "activity": "daily-yap"} for i in range(12)]
        result = compact_history(rows)
        self.assertEqual(len(result), 8)
        self.assertEqual(result[-1]["transcript"], "sentence 11")
        self.assertEqual(compact_history(["malformed", None, {"transcript": "valid"}]), [
            {"activity": "practice", "transcript": "valid", "created_at": ""}
        ])


if __name__ == "__main__":
    unittest.main()
