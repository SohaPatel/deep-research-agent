from llm.llm_factory import LLMFactory
from .base_agent import BaseAgent


class SummarizationAgent(
    BaseAgent
):

    def __init__(self):
        self.llm = LLMFactory.create()

    async def run(
        self,
        findings: list[str],
    ) -> str:

        prompt = (
            "Summarize findings:\n\n"
            + "\n".join(findings)
        )

        return await self.llm.generate(
            prompt
        )