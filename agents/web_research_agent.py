from ddgs import DDGS

from models import Finding
from llm.llm_factory import LLMFactory
from utils.citation_registry import CitationRegistry
from .base_agent import BaseAgent


class WebResearchAgent(BaseAgent):

    def __init__(self, registry: CitationRegistry):
        self.llm = LLMFactory.create()
        self.registry = registry

    async def run(
        self,
        task_id: str,
        question: str,
        context: list[Finding] | None = None,
    ) -> Finding:

        snippets = []
        raw_sources = []

        dependency_text = ""

        if context:
            dependency_text = "\n\n".join(f.summary for f in context)

        search_query = question
        
        if dependency_text:
            search_query = (
                f"{question} "
                f"{dependency_text[:500]}"
            )

        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(search_query, max_results=10))

                blocked_domains = [
                    "linkedin.com",
                    "medium.com",
                ]

                for r in results:

                    url = r.get("href", "")

                    if any(domain in url.lower() for domain in blocked_domains):
                        continue

                    raw_sources.append(
                        {
                            "title": r.get("title", ""),
                            "url": url,
                            "excerpt": r.get("body", ""),
                        }
                    )

        except Exception as e:
            return Finding(
                task_id=task_id,
                summary=f"Search failed: {e}",
                sources=[],
            )

        # =========================
        # REGISTER CITATIONS GLOBALLY
        # =========================

        sources = self.registry.register_batch(task_id, raw_sources)

        # Build citation-tagged snippets (NOW GLOBAL IDs)
        for src in sources:
            snippets.append(
                f"[{src['id']}] Title: {src['title']}\nSnippet: {src['excerpt']}"
            )

        source_text = "\n\n".join(snippets)

        prompt = f"""
You are a professional research analyst.

Research Question:
{question}

IMPORTANT:
- Answer ONLY this question.
- Stay strictly on topic.
- Ignore unrelated search results.
- Do not invent facts.
- Do not introduce new topics.

Search Results:
{source_text}

Write a research finding.

Requirements:

- 5-8 paragraphs
- Synthesize evidence from multiple sources
- Explain trends and key insights
- Mention statistics whenever available
- Mention uncertainties when sources disagree
- Use citations like [src-1], [src-2]
- Every factual claim should have citations
- Do NOT include URLs
"""
        print("\n===== SEARCH QUERY =====")
        print(search_query)
        print("========================\n")
        summary = await self.llm.generate(prompt)

        print("\n===== AGENT GENERATED =====")
        print(task_id)
        print(summary[:200])
        print("Sources:", len(sources))

        return Finding(
            task_id=task_id,
            summary=summary,
            sources=sources,
        )
    
   