from models import Citation, Finding
from .base_agent import BaseAgent
import re


class CitationAgent(BaseAgent):

    async def run(self, findings: list[Finding]) -> list[Citation]:
        """
        Builds the Citation list for the final report.

        Uses the src-N IDs already assigned by CitationRegistry during
        research — does NOT reassign new IDs.
        """
        citations: list[Citation] = []
        seen_ids = set()

        for finding in findings:

            if not getattr(finding, "sources", None):
                continue

            for src in finding.sources:

                # Use the ID already assigned by CitationRegistry
                src_id = src.get("id")
                url = src.get("url")

                if not src_id or src_id in seen_ids:
                    continue

                seen_ids.add(src_id)

                citations.append(
                    Citation(
                        id=src_id,           # e.g. "src-7" from registry
                        title=src.get("title", "Untitled Source"),
                        url=url or "",
                        authors=[],
                        publication="Web",
                        excerpt=src.get("excerpt", ""),
                    )
                )

        return citations

    def validate(self, text: str, citations: list[Citation]) -> dict:
        """
        Checks for orphaned citations (used in text but not in citation list)
        and unused citations (defined but never referenced in text).
        """
        available = {c.id for c in citations}
        found_in_text = set(
            f"src-{n}" for n in re.findall(r"\[src-(\d+)\]", text)
        )

        orphan = sorted(found_in_text - available)   # used but not defined
        missing = sorted(available - found_in_text)  # defined but not used

        return {
            "used": sorted(found_in_text),
            "available": sorted(available),
            "orphan": orphan,
            "missing": missing,
            "valid": len(orphan) == 0,
        }
