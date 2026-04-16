"""
Anthropic Claude provider.
Uses the Messages API via standard urllib.
"""

import json
import urllib.request
import urllib.error
from typing import Any, Dict, List

from wikigen.providers import LLMProvider


class AnthropicProvider(LLMProvider):
    """Anthropic Claude Messages API provider."""

    API_URL = "https://api.anthropic.com/v1/messages"
    API_VERSION = "2023-06-01"

    def __init__(self, config: Dict[str, Any]) -> None:
        self.api_key = config.get("api_key", "")
        self.model = config.get("model", "claude-3-haiku-20240307")
        self.max_tokens = int(config.get("max_tokens", 2048))
        self.temperature = float(config.get("temperature", 0.3))

        if not self.api_key:
            raise ValueError(
                "Anthropic API key is required. "
                "Set ANTHROPIC_API_KEY environment variable or run: wikigen config --set api_key=YOUR_KEY"
            )

    def name(self) -> str:
        return "anthropic"

    def complete(self, messages: List[Dict[str, str]], **kwargs: Any) -> str:
        # Separate system message if present
        system_prompt = ""
        user_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_prompt = msg["content"]
            else:
                user_messages.append(msg)

        payload: Dict[str, Any] = {
            "model": self.model,
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            "temperature": kwargs.get("temperature", self.temperature),
            "messages": user_messages,
        }
        if system_prompt:
            payload["system"] = system_prompt

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.API_URL,
            data=data,
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": self.API_VERSION,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                return result["content"][0]["text"].strip()
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Anthropic API error {e.code}: {body[:500]}"
            ) from e
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            raise RuntimeError(f"Unexpected Anthropic response format: {e}") from e
