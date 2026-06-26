from models.report import Report
from models.citation import Citation
from models.research_state import ResearchState
from agents.citation_agent import CitationAgent


class ReportGenerator:
    """
    Generates the final report and appends a validated reference list.
    """

    def generate(
        self,
        state: ResearchState,
        synthesized_text: str,
        citations: list[Citation],
    ) -> Report:

        # Validate citations before rendering
        citation_result = CitationAgent().validate(
            text=synthesized_text,
            citations=citations
        )

        if not citation_result["valid"]:
            orphans = citation_result.get("orphan", [])
            print(f"\n⚠️ ReportGenerator: {len(orphans)} orphaned citation(s): {orphans}")

        # Build ONE unified reference section
        # Uses the exact src-N IDs from CitationRegistry (via citations list)
        references = []
        for c in sorted(citations, key=lambda x: int(x.id.replace("src-", ""))):
            ref = (
                f"{c.id}\n"
                f"Title: {c.title}\n"
                f"URL: {c.url}\n"
                f"Authors: {', '.join(c.authors)}\n"
                f"Publication: {c.publication}\n"
                f"Excerpt: {c.excerpt}\n"
            )
            references.append(ref)

        report_text = (
            synthesized_text
            + "\n\nReferences\n"
            + "\n".join(references)
        )

        return Report(
            content=report_text,
            citations=citations,
        )
