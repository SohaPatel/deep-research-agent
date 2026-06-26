from collections import defaultdict, deque
from models import Task


class DAGBuilder:

    def build(self, tasks: list[Task]):
        graph = defaultdict(list)
        indegree = {}

        for task in tasks:
            indegree[task.id] = 0

        for task in tasks:
            for dep in task.dependencies:
                graph[dep].append(task.id)
                indegree[task.id] += 1

        return graph, indegree

    def execution_levels(self, tasks: list[Task]):
        graph, indegree = self.build(tasks)

        task_map = {t.id: t for t in tasks}

        queue = deque(
            [
                task_id
                for task_id, degree in indegree.items()
                if degree == 0
            ]
        )

        levels = []

        while queue:
            size = len(queue)
            level = []

            for _ in range(size):
                node = queue.popleft()
                level.append(task_map[node])

                for child in graph[node]:
                    indegree[child] -= 1
                    if indegree[child] == 0:
                        queue.append(child)

            levels.append(level)

        return levels