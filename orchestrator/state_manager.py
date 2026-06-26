from models import Finding


class StateManager:

    def __init__(self):

        self.findings: dict[
            str,
            Finding,
        ] = {}

        self.degraded_tasks: set[
            str
        ] = set()

    def add_finding(
        self,
        task_id: str,
        finding: Finding,
    ):

        self.findings[
            task_id
        ] = finding

    def get_finding(
        self,
        task_id: str,
    ):

        return self.findings.get(
            task_id
        )

    def mark_degraded(
        self,
        task_id: str,
    ):

        self.degraded_tasks.add(
            task_id
        )

    def is_degraded(
        self,
        task_id: str,
    ):

        return (
            task_id
            in self.degraded_tasks
        )

def add_citation(
    self,
    citation,
):
    self.citations.append(
        citation
    )


def get_citations(
    self,
):
    return self.citations