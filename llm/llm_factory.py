from config import settings
from llm.gemini_provider import GeminiProvider
from llm.groq_provider import GroqProvider
from llm.openai_provider import OpenAIProvider
from llm.mock_provider import MockProvider


class LLMFactory:

    @staticmethod
    def create():
        provider = (settings.DEFAULT_PROVIDER or "").strip().lower()

        print(f"\n[LLMFactory] Using provider: {provider}\n")

        if provider == "gemini":
            return GeminiProvider()

        if provider == "openai":
            return OpenAIProvider()

        if provider == "groq":
            return GroqProvider()

        if provider == "mock":
            return MockProvider()

        raise ValueError(f"Unknown provider: {provider}")