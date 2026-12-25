import json
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.diagnostics.engine import DiagnosticEngine
from app.llm_gateway.gateway import LLMGateway


class TestAIServiceWave4(unittest.TestCase):
    def test_retries_once_on_malformed_json_and_succeeds(self):
        calls = {"n": 0}

        def fake_post(url, body, headers):
            calls["n"] += 1
            if calls["n"] == 1:
                return {"message": {"content": "Sorry, here is plain text instead of JSON"}}
            return {
                "message": {
                    "content": json.dumps(
                        {
                            "summary": "Missing DB_PASS env var caused crash.",
                            "root_cause": "MISSING_ENV_VAR",
                            "evidence_lines": ["Error: DB_PASS is required"],
                            "suggested_fix": "Add DB_PASS in Project Settings > Secrets.",
                            "confidence_score": 0.9,
                        }
                    )
                }
            }

        engine = DiagnosticEngine(LLMGateway(provider="ollama", http_post=fake_post))
        res = engine.diagnose(["ERROR DB_PASS is required password=leakme"], {"release": "v2"})
        self.assertEqual(calls["n"], 2)
        self.assertEqual(res["status"], "succeeded")
        self.assertTrue(res["repaired"])
        self.assertEqual(res["report"]["root_cause"], "MISSING_ENV_VAR")

    def test_graceful_fallback_when_both_attempts_invalid(self):
        def always_bad(url, body, headers):
            return {"message": {"content": "still not json"}}

        engine = DiagnosticEngine(LLMGateway(provider="ollama", http_post=always_bad))
        res = engine.diagnose(["ERROR boom secret=hideme"], {"release": "v2"})
        self.assertEqual(res["status"], "failed")
        self.assertIsNone(res["report"])
        self.assertNotIn("hideme", res["fallback_logs"])


if __name__ == "__main__":
    unittest.main()
