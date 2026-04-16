"""
Ollama local LLM provider.
Connects to Ollama REST API (default: http://localhost:11434).
"""

import json
import urllib.request
import urllib.error
from typing import Any, Dict, List

from wikigen.providers import LLMProvider


class OllamaProvider(LLMProvider):
    """Ollama local LLM provider."""

    def __init__(self, config: Dict[str, Any]) -> None:
        self.base_url = (config.get("ollama_base") or "http://localhost:11434").rstrip("/")
        self.model = config.get("model", "llama3")
        self.max_tokens = int(config.get("max_tokens", 2048))
        self.temperature = float(config.get("temperature", 0.3))

    def name(self) -> str:
        return "ollama"

    def complete(self, messages: List[Dict[str, str]], **kwargs: Any) -> str:
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "num_predict": kwargs.get("max_tokens", self.max_tokens),
                "temperature": kwargs.get("temperature", self.temperature),
            },
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                return result["message"]["content"].strip()
        except urllib.error.URLError as e:
            raise RuntimeError(
                f"Cannot connect to Ollama at {self.base_url}. "
                "Make sure Ollama is running: https://ollama.com"
            ) from e
        except (KeyError, json.JSONDecodeError) as e:
            raise RuntimeError(f"Unexpected Ollama response: {e}") from e
