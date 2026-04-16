"""
wikigen LLM provider base class and factory.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def complete(self, messages: List[Dict[str, str]], **kwargs: Any) -> str:
        """Send messages and return the assistant response text."""
        ...

    @abstractmethod
    def name(self) -> str:
        """Provider name."""
        ...


def get_provider(config: Dict[str, Any]) -> "LLMProvider":
    """
    Factory: return the appropriate LLMProvider based on config.
    """
    provider_name = config.get("provider", "openai").lower()

    if provider_name == "openai":
        from wikigen.providers.openai_provider import OpenAIProvider
        return OpenAIProvider(config)
    elif provider_name == "anthropic":
        from wikigen.providers.anthropic_provider import AnthropicProvider
        return AnthropicProvider(config)
    elif provider_name == "ollama":
        from wikigen.providers.ollama_provider import OllamaProvider
        return OllamaProvider(config)
    else:
        raise ValueError(
            f"Unknown provider: '{provider_name}'. "
            "Supported providers: openai, anthropic, ollama"
        )
