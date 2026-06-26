import asyncio
from collections import defaultdict
from typing import List, Dict, Set

from models import Task, Finding
from orchestrator.task_executor import TaskExecutor


class DAGExecutor:
    """
    Executes tasks in a dependency-aware DAG with parallel execution.
    """

    def __init__(self):
        self.task_executor = TaskExecutor()

    async def execute(self, tasks: List[Task], initial_context: List[Finding]):

        # Build adjacency + indegree map
        graph: Dict[str, List[str]] = defaultdict(list)
        indegree: Dict[str, int] = defaultdict(int)
        task_map: Dict[str, Task] = {t.id: t for t in tasks}

        for task in tasks:
            for dep in task.dependencies:
                graph[dep].append(task.id)
                indegree[task.id] += 1

        # queue of ready tasks
        ready = [
            t.id for t in tasks
            if indegree[t.id] == 0
        ]

        results: Dict[str, Finding] = {}
        failed: Set[str] = set()

        while ready:

            # 🔥 PARALLEL EXECUTION BATCH
            batch = ready
            ready = []

            async def run_task(task_id: str):
                task = task_map[task_id]

                context = [
                    results[d]
                    for d in task.dependencies
                    if d in results
                ] + initial_context

                result, has_failed = await self.task_executor.execute(
                    task,
                    context,
                )

                return task_id, result, has_failed

            responses = await asyncio.gather(
                *(run_task(tid) for tid in batch)
            )

            for task_id, result, has_failed in responses:

                if has_failed or result is None:
                    failed.add(task_id)
                    continue

                results[task_id] = result

                # reduce dependencies
                for neighbor in graph[task_id]:
                    indegree[neighbor] -= 1
                    if indegree[neighbor] == 0:
                        ready.append(neighbor)

        return list(results.values()), list(failed)