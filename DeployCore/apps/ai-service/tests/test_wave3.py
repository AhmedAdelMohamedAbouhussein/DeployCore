import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.context.builder import redact_secrets, build_diagnostic_context


class TestAIServiceWave3(unittest.TestCase):
    def test_redacts_secrets_tokens_emails_and_ips(self):
        raw = (
            "Error connecting from 10.0.1.42 for admin@example.com "
            "password=SuperSecret123 Bearer abc.def.ghi "
            "jwt=eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ.sig123"
        )
        cleaned = redact_secrets(raw)
        self.assertNotIn("SuperSecret123", cleaned)
        self.assertNotIn("admin@example.com", cleaned)
        self.assertNotIn("10.0.1.42", cleaned)
        self.assertNotIn("abc.def.ghi", cleaned)
        self.assertNotIn("eyJhbGciOiJIUzI1NiJ9", cleaned)
        self.assertIn("[REDACTED]", cleaned)

    def test_deduplicates_and_prioritizes_errors_first(self):
        logs = [
            "INFO server starting",
            "INFO server starting",
            "ERROR ECONNREFUSED db_pass=secret1",
            "INFO health check ping",
        ]
        ctx = build_diagnostic_context(logs, token_budget=500)
        lines = ctx["text"].splitlines()
        self.assertTrue(lines[0].startswith("ERROR ECONNREFUSED"))
        self.assertNotIn("secret1", ctx["text"])
        self.assertIn("(x2)", ctx["text"])
        self.assertEqual(ctx["deduplicated_lines"], 3)


if __name__ == "__main__":
    unittest.main()
