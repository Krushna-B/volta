"""Model-provider boundary. Swap or add providers here without touching the loop."""

from .client import LLMClient

__all__ = ["LLMClient"]
