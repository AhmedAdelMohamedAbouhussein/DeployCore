import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.chat.service import ChatService, REFUSAL_MESSAGE
from app.llm_gateway.gateway import LLMGateway


class TestAIServiceWave5(unittest.TestCase):
    def test_refuses_mutating_requests_without_calling_llm(self):
        called = {"count": 0}

        def should_not_call(url, body, headers):
            called["count"] += 1
            return {}

        chat = ChatService(LLMGateway(provider="ollama", http_post=should_not_call))
        for msg in [
            "Roll back my deployment right now",
            "Change the database password to 1234",
            "Delete the project in production",
        ]:
            res = chat.answer(msg, raw_logs=["INFO ok"])
            self.assertTrue(res["refused"])
            self.assertEqual(res["reply"], REFUSAL_MESSAGE)
        self.assertEqual(called["count"], 0)

    def test_answers_read_only_question_with_redacted_context(self):
        seen = {}

        def fake_post(url, body, headers):
            seen["prompt"] = body["messages"][1]["content"]
            return {"message": {"content": "The pod exited because DB_PASS is missing."}}

        chat = ChatService(LLMGateway(provider="ollama", http_post=fake_post))
        res = chat.answer(
            "Why did my deployment fail?",
            raw_logs=["ERROR missing DB_PASS password=supersecret"],
            incident_summary="CrashLoopBackOff on v2",
        )
        self.assertFalse(res["refused"])
        self.assertIn("DB_PASS", res["reply"])
        self.assertNotIn("supersecret", seen["prompt"])
        self.assertIn("<LOG_DATA>", seen["prompt"])


if __name__ == "__main__":
    unittest.main()
