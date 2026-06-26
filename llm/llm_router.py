from llm.gemini_provider import (
    GeminiProvider
)
from llm.groq_provider import (
    GroqProvider
)


class LLMRouter:
    def __init__(self):
        self.providers = {
            "groq": GroqProvider(),
            "gemini": GeminiProvider(),
        }

    def get_provider(
        self,
        preferred: str,
    ):
        return self.providers[preferred]