from collections import OrderedDict
import re


class CitationInjector:
    
    @staticmethod
    def inject(
        text: str,
        findings: list,
    ) -> str:

        if not text:
            return text

        url_to_id = OrderedDict()
        counter = 1

        for finding in findings:

            if not getattr(
                finding,
                "sources",
                None,
            ):
                continue

            for src in finding.sources:

                url = src.get("url")

                if (
                    not url
                    or url in url_to_id
                ):
                    continue

                url_to_id[url] = (
                    f"src-{counter}"
                )
                counter += 1

        if not url_to_id:
            return text

        existing = re.findall(
            r"\[src-\d+\]",
            text,
        )

        if existing:
            return text

        lines = [
            text.rstrip(),
            "",
            "Sources Used:",
        ]

        for url, cid in url_to_id.items():
            lines.append(
                f"[{cid}] {url}"
            )

        return "\n".join(lines)