def compress_text(text: str, max_chars: int = 1200) -> str:
    """
    Prevents token explosion in LLM calls.
    """
    if len(text) <= max_chars:
        return text

    return text[:max_chars] + "\n...[truncated]"