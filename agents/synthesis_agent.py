from llm.llm_factory import LLMFactory
from .base_agent import BaseAgent
from models import Finding

def format_citation(c):
    return {
        "id": getattr(c, "id", ""),
        "title": getattr(c, "title", ""),
        "url": getattr(c, "url", ""),
    }

class SynthesisAgent(BaseAgent):

    def __init__(self):
        self.llm = LLMFactory.create()

    def _safe_citation(self, c):
        """
        Works for both dict and Pydantic objects
        """
        if isinstance(c, dict):
            return {
                "id": c.get("id", ""),
                "title": c.get("title", ""),
                "url": c.get("url", ""),
            }

        return {
            "id": getattr(c, "id", ""),
            "title": getattr(c, "title", ""),
            "url": getattr(c, "url", ""),
        }

    async def run(
        self,
        original_query: str,
        findings: list[Finding],
        citations: list[dict] | None = None
    ):

        if not findings:
            return "No findings available to synthesize."

        # -------------------------
        # FORMAT FINDINGS
        # -------------------------
        findings_text = "\n\n".join(
            f"[Task {f.task_id}]\n{f.summary}"
            for f in findings
        )

        # -------------------------
        # FORMAT CITATIONS
        # -------------------------
        citations_text = ""

        citations_text = ""

        if citations:
            normalized = [format_citation(c) for c in citations]

            citations_text = "\n".join(
                f"[{c['id']}] {c['title']} - {c['url']}"
                for c in normalized
                if c["id"]
            )
        # -------------------------
        # PROMPT
        # -------------------------
        prompt = f"""
You are a research synthesis agent.

Task:
- Convert findings into a structured report
- Use ONLY provided citations
- Do NOT invent facts

Rules:
- Every sentence must include [src-x]
- If no evidence exists: say "Insufficient evidence in sources"

Format:
# Title
## Executive Summary
## Introduction
## Analysis
## Conclusion
## References

Findings:
{findings_text}

References:
{citations_text}
"""

        return await self.llm.generate(
            prompt=prompt,
            system_prompt="You are a senior research analyst writing structured research reports."
        )