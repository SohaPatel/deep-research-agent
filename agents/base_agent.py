from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """
    Minimal base class for all agents.
    Provides a unified LLM calling interface across providers.
    """

    @abstractmethod
    async def run(self, *args, **kwargs):
        """
        All agents must implement this.
        """
        pass

    def llm_call(self, llm, prompt: str):
        """
        Unified compatibility layer for all LLM providers.

        Supports:
        - GeminiProvider
        - OpenAIProvider
        - GroqProvider
        - MockProvider
        """

        # Preferred async-style APIs
        if hasattr(llm, "generate"):
            return llm.generate(prompt)

        if hasattr(llm, "chat"):
            return llm.chat(prompt)

        if hasattr(llm, "complete"):
            return llm.complete(prompt)

        if hasattr(llm, "generate_content"):
            return llm.generate_content(prompt)

        # Fallback safety
        raise AttributeError(
            f"Unsupported LLM provider interface: {type(llm)}"
        )