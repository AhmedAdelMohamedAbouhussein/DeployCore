import json
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.prompts.manager import (
    PROMPT_VERSION,
    build_diagnosis_prompt,
    validate_diagnosis_json,
)
from app.llm_gateway.gateway import LLMGateway


class TestAIServiceWave1(unittest.TestCase):
    def test_prompt_wraps_logs_as_untrusted_data(self):
        prompt = build_diagnosis_prompt("Error: missing DB_PASS", {"release": "v2"})
        self.assertEqual(prompt["version"], PROMPT_VERSION)
        self.assertIn("<LOG_DATA>", prompt["user"])
        self.assertIn("</LOG_DATA>", prompt["user"])
        self.assertIn("Error: missing DB_PASS", prompt["user"])

    def test_validate_diagnosis_json_accepts_valid_payload(self):
        raw = json.dumps(
            {
                "summary": "App crashed because DB_PASS is unset.",
                "root_cause": "MISSING_ENV_VAR",
                "evidence_lines": ["Error: DB_PASS is required"],
                "suggested_fix": "Add DB_PASS in Project Settings > Secrets.",
                "confidence_score": 0.92,
            }
        )
        ok, data, errors = validate_diagnosis_json(raw)
        self.assertTrue(ok)
        self.assertEqual(errors, [])
        self.assertEqual(data["root_cause"], "MISSING_ENV_VAR")

    def test_validate_diagnosis_json_rejects_bad_score_or_invalid_json(self):
        ok, _, errors = validate_diagnosis_json("not json")
        self.assertFalse(ok)
        self.assertTrue(any("Invalid JSON" in e for e in errors))

        raw_bad_score = json.dumps(
            {
                "summary": "x",
                "root_cause": "UNKNOWN",
                "evidence_lines": [],
                "suggested_fix": "y",
                "confidence_score": 1.5,
            }
        )
        ok2, _, errors2 = validate_diagnosis_json(raw_bad_score)
        self.assertFalse(ok2)
        self.assertTrue(any("confidence_score" in e for e in errors2))

    def test_gateway_switches_ollama_provider_with_mock_transport(self):
        captured = {}

        def fake_post(url, body, headers):
            captured["url"] = url
            captured["body"] = body
            return {
                "message": {
                    "content": json.dumps(
                        {
                            "summary": "Mock ok",
                            "root_cause": "PORT_MISMATCH",
                            "evidence_lines": ["listening on 8080"],
                            "suggested_fix": "Set runtime.port to 8080",
                            "confidence_score": 0.85,
                        }
                    )
                }
            }

        gw = LLMGateway(provider="ollama", http_post=fake_post)
        res = gw.complete("sys", "user")
        self.assertEqual(res["provider"], "ollama")
        self.assertTrue(captured["url"].endswith("/api/chat"))
        ok, _, _ = validate_diagnosis_json(res["content"])
        self.assertTrue(ok)

    def test_gateway_rejects_unknown_provider(self):
        with self.assertRaises(ValueError):
            LLMGateway(provider="unknown").complete("s", "u")


if __name__ == "__main__":
    unittest.main()
