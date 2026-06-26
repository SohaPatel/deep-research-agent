import re
from typing import List
from models import Finding


class CitationGuard:
    """
    Ensures synthesis input is citation-safe.
    Prevents hallucinated or uncited claims from entering final report.
    """

    CITATION_PATTERN = re.compile(r"\[src-\d+\]")

    @staticmethod
    def validate_findings(findings: List[Finding]) -> List[Finding]:
        """
        Filters findings that do not contain citations.
        """

        valid = []

        for f in findings:
            if not f.summary:
                continue

            # must contain at least one citation
            if CitationGuard.CITATION_PATTERN.search(f.summary):
                valid.append(f)

        return valid

    @staticmethod
    def enforce_citation_density(text: str) -> bool:
        """
        Ensures output has citations per sentence.
        """

        sentences = re.split(r"(?<=[.!?]) +", text)

        for s in sentences:
            if not CitationGuard.CITATION_PATTERN.search(s):
                return False

        return True
    