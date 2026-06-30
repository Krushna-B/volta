"""Thin wrapper over the Anthropic SDK. The single place that knows the provider."""

from anthropic import Anthropic

from .. import config


class LLMClient:
    def __init__(self) -> None:
        self._client = Anthropic(api_key=config.api_key())

    def complete(self, *, system, tools, messages, max_tokens: int = 8000):
        return self._client.messages.create(
            model=config.MODEL,
            max_tokens=max_tokens,
            system=system,
            tools=tools,
            messages=messages,
        )
