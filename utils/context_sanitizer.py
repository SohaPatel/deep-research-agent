from models.research_state import Finding


def sanitize_findings(findings):
    cleaned = []

    for f in findings[:5]:
        cleaned.append(
            Finding(
                task_id=f.task_id,
                summary=f.summary[:800],
                sources=f.sources[:3] if f.sources else []
            )
        )

    return cleaned

 