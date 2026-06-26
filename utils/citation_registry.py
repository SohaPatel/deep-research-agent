from typing import Dict, List
from dataclasses import dataclass


@dataclass
class CitationItem:
    id: str
    title: str
    url: str
    excerpt: str
    task_id: str


class CitationRegistry:
    """
    Single source of truth for all citations in the system.
    Ensures:
    - No duplicate src-N across tasks
    - Deterministic citation assignment
    - Global registry for validation
    """

    def __init__(self):
        self._counter = 1
        self._registry: Dict[str, CitationItem] = {}

    def register_batch(self, task_id: str, sources: List[dict]) -> List[dict]:
        """
        Converts raw sources into globally unique citations.
        """

        enriched = []

        for src in sources:
            cid = f"src-{self._counter}"
            self._counter += 1

            item = CitationItem(
                id=cid,
                title=src.get("title", ""),
                url=src.get("url", ""),
                excerpt=src.get("excerpt", ""),
                task_id=task_id,
            )

            self._registry[cid] = item

            enriched.append(
                {
                    "id": cid,
                    "title": item.title,
                    "url": item.url,
                    "excerpt": item.excerpt,
                    "task_id": task_id,
                }
            )

        return enriched

    def get_all(self) -> List[CitationItem]:
        return list(self._registry.values())

    def get_by_id(self, cid: str) -> CitationItem | None:
        return self._registry.get(cid)