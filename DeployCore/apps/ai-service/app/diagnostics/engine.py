"""
A5 — Diagnostic Engine (Wave 4)
Orchestrates A2 (Context Builder) -> A3 (Prompt Manager) -> A4 (LLM Gateway).
Enforces structured JSON output with ONE automatic repair-prompt retry,
then graceful fallback (SRS FR8.2 / TC-15). Strictly advisory.
"""
from typing import Any, Dict, List

from app.context.builder import build_diagnostic_context
from app.llm_gateway.gateway import LLMGateway
from app.prompts.manager import build_diagnosis_prompt, validate_diagnosis_json


class DiagnosticEngine:
    def __init__(self, gateway: LLMGateway, token_budget: int = 3000):
        self.gateway = gateway
        self.token_budget = token_budget

    def diagnose(
        self,
        raw_logs: List[str],
        metadata: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        ctx = build_diagnostic_context(raw_logs, token_budget=self.token_budget)
        prompt = build_diagnosis_prompt(ctx["text"], metadata=metadata)

        # Attempt 1
        resp = self.gateway.complete(prompt["system"], prompt["user"])
        ok, parsed, errors = validate_diagnosis_json(resp["content"])
        if ok:
            return {
                "status": "succeeded",
                "repaired": False,
                "prompt_version": prompt["version"],
                "provider": resp["provider"],
                "model_used": resp["model"],
                "report": parsed,
                "context_stats": {
                    "original_lines": ctx["original_lines"],
                    "deduplicated_lines": ctx["deduplicated_lines"],
                    "truncated": ctx["truncated"],
                },
            }

        # Single repair-prompt retry (TC-15)
        repair_user = (
            f"Your previous response did not match the required JSON schema.\n"
            f"Validation errors: {'; '.join(errors)}\n"
            f"Original prompt:\n{prompt['user']}\n\n"
            f"Return ONLY a valid JSON object with fields: "
            f"summary, root_cause, evidence_lines, suggested_fix, confidence_score."
        )
        repair_resp = self.gateway.complete(prompt["system"], repair_user)
        ok2, parsed2, errors2 = validate_diagnosis_json(repair_resp["content"])
        if ok2:
            return {
                "status": "succeeded",
                "repaired": True,
                "prompt_version": prompt["version"],
                "provider": repair_resp["provider"],
                "model_used": repair_resp["model"],
                "report": parsed2,
                "context_stats": {
                    "original_lines": ctx["original_lines"],
                    "deduplicated_lines": ctx["deduplicated_lines"],
                    "truncated": ctx["truncated"],
                },
            }

        # Graceful fallback — never crashes the incident view
        return {
            "status": "failed",
            "repaired": False,
            "prompt_version": prompt["version"],
            "provider": repair_resp["provider"],
            "model_used": repair_resp["model"],
            "report": None,
            "errors": errors2,
            "fallback_logs": ctx["text"],
        }
