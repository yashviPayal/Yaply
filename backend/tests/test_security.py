import unittest
from fastapi import HTTPException

from app.security import enforce_rate_limit
from app.main import _looks_like_audio


class SecurityGuardTests(unittest.TestCase):
    def test_rate_limit_blocks_requests_over_limit(self):
        user_id = "test-rate-limit-user"
        enforce_rate_limit(user_id, "unit-test", 1, 3600)
        with self.assertRaises(HTTPException) as context:
            enforce_rate_limit(user_id, "unit-test", 1, 3600)
        self.assertEqual(context.exception.status_code, 429)

    def test_audio_signature_rejects_non_audio_content(self):
        self.assertTrue(_looks_like_audio(b"\x1aE\xdf\xa3" + b"webm-data"))
        self.assertTrue(_looks_like_audio(b"OggS" + b"ogg-data"))
        self.assertFalse(_looks_like_audio(b"<html>not audio</html>"))


if __name__ == "__main__":
    unittest.main()
