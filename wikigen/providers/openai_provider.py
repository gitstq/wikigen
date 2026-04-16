"""
OpenAI-compatible LLM provider.
Works with OpenAI API and any OpenAI-compatible endpoint (e.g., LM Studio, vLLM).
Uses only Python standard library (urllib + json).
"""

import json
import urllib.request
import urllib.error
from typing import Any, Dict, List

from wikigen.providers import LLMProvider


class OpenAIProvider(LLMProvider):
    """OpenAI Chat Completions API provider."""

    DEFAULT_BASE = "https://api.openai.com/v1"

    def __init__(self, config: Dict[str, Any]) -> None:
        self.api_key = config.get("api_key", "")
        self.model = config.get("model", "gpt-4o-mini")
        self.api_base = (config.get("api_base") or self.DEFAULT_BASE).rstrip("/")
        self.max_tokens = int(config.get("max_tokens", 2048))
        self.temperature = float(config.get("temperature", 0.3))

        if not self.api_key:
            raise ValueError(
                "OpenAI API key is required. "
                "Set OPENAI_API_KEY environment variable or run: wikigen config --set api_key=YOUR_KEY"
            )

    def name(self) -> str:
        return "openai"

    def complete(self, messages: List[Dict[str, str]], **kwargs: Any) -> str:
        url = f"{self.api_base}/chat/completions"
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            "temperature": kwargs.get("temperature", self.temperature),
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                return result["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"OpenAI API error {e.code}: {body[:500]}"
            ) from e
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            raise RuntimeError(f"Unexpected OpenAI response format: {e}") from e
