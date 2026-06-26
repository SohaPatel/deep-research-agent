from models import Task
from .state_manager import (
    StateManager
)


class ContextInjector:

    def get_context(
        self,
        task: Task,
        state: StateManager,
    ):

        context = []

        for dep in task.dependencies:

            finding = (
                state.get_finding(
                    dep
                )
            )

            if finding:
                context.append(
                    finding
                )

        return context