"""Small shared helpers."""


def trim(text: str, limit: int = 6000) -> str:
    """Cap text length so large tool outputs don't blow up the model context"""
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... [truncated {len(text) - limit} chars]"
