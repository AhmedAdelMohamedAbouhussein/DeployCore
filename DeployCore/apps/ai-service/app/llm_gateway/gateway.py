"""
A4 — LLM Gateway (Wave 1)
Pluggable adapter supporting Ollama (local), OpenAI, and Google Gemini.
Provider is selected via configuration (LLM_PROVIDER) with zero code changes (NFR5).
Uses Python stdlib urllib so it works with zero third-party dependencies.
"""
import json
import os
import urllib.request
from typing import Any, Callable, Dict, Optional


class LLMGateway:
    def __init__(
        self,
        provider: Optional[str] = None,
        http_post: Optional[Callable[[str, Dict[str, Any], Dict[str, str]], Dict[str, Any]]] = None,
    ):
        self.provider = (provider or os.getenv("LLM_PROVIDER", "ollama")).lower()
        self.http_post = http_post or self._default_http_post

    def _default_http_post(
        self, url: str, body: Dict[str, Any], headers: Dict[str, str]
    ) -> Dict[str, Any]:
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", **headers},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def complete(self, system_prompt: str, user_prompt: str) -> Dict[str, str]:
        if self.provider == "ollama":
            return self._call_ollama(system_prompt, user_prompt)
        if self.provider == "openai":
            return self._call_openai(system_prompt, user_prompt)
        if self.provider == "gemini":
            return self._call_gemini(system_prompt, user_prompt)
        raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def _call_ollama(self, system_prompt: str, user_prompt: str) -> Dict[str, str]:
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        resp = self.http_post(
            f"{base_url}/api/chat",
            {
                "model": model,
                "stream": False,
                "format": "json",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            {},
        )
        return {
            "provider": "ollama",
            "model": model,
            "content": resp.get("message", {}).get("content", ""),
        }

    def _call_openai(self, system_prompt: str, user_prompt: str) -> Dict[str, str]:
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        resp = self.http_post(
            "https://api.openai.com/v1/chat/completions",
            {
                "model": model,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            {"Authorization": f"Bearer {api_key}"},
        )
        content = resp["choices"][0]["message"]["content"]
        return {"provider": "openai", "model": model, "content": content}

    def _call_gemini(self, system_prompt: str, user_prompt: str) -> Dict[str, str]:
        api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required when LLM_PROVIDER=gemini")
        model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={api_key}"
        )
        resp = self.http_post(
            url,
            {
                "contents": [
                    {"parts": [{"text": f"{system_prompt}\n\n{user_prompt}"}]}
                ],
                "generationConfig": {"responseMimeType": "application/json"},
            },
            {},
        )
        content = resp["candidates"][0]["content"]["parts"][0]["text"]
        return {"provider": "gemini", "model": model, "content": content}
