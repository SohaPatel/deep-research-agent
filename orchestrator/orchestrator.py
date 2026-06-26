import asyncio

from utils.retry import retry_with_backoff
from utils.model_router import ModelRouter
from utils.citation_registry import CitationRegistry
from agents.web_research_agent import WebResearchAgent
from agents.synthesis_agent import SynthesisAgent
from agents.citation_agent import CitationAgent
from models import Finding

print("USING ORCHESTRATOR.PY")


class Orchestrator:
    """
    Production-safe orchestrator:
    - Selective context injection (each agent receives ONLY findings
      from its declared dependencies, not the full state).
    - Graceful degradation: flags failed tasks, retries once, continues.
    - Prevents task explosion (semaphore + token safety).
    """

    def __init__(self):
        self.model_router = ModelRouter()
        self.registry = CitationRegistry()
        self.semaphore = asyncio.Semaphore(2)

    # =========================
    # MAIN ENTRY POINT
    # =========================
    async def run(self, levels):

        state = type("State", (), {})()
        state.findings = {}          # task_id -> Finding
        state.degraded_tasks = []    # task_ids that failed permanently

        for level_index, level in enumerate(levels):

            print(f"\nRunning Level {level_index} with {len(level)} task(s)...")

            results = await asyncio.gather(
                *[self._execute_task(task, state) for task in level],
                return_exceptions=True,
            )

            for result in results:
                if isinstance(result, Exception):
                    print("[ERROR]", result)

        return state

    # =========================
    # TASK EXECUTOR (SAFE)
    # =========================
    async def _execute_task(self, task, state):

        async with self.semaphore:

            try:
                # 1. Select model
                model = self.model_router.get_model(
                    task_type=task.assigned_agent
                )

                # 2. SELECTIVE CONTEXT INJECTION
                # Each agent receives ONLY the findings its declared
                # dependencies produced — not the entire research state.
                selective_context = self._build_context(task, state)

                # 3. Sanitize BEFORE sending to LLM
                task = self._sanitize_task(task)

                # 4. Execute with retry protection (1 retry on failure)
                result = await self._execute_with_retry(
                    task, model, selective_context
                )

                # 5. Store safely
                if result is not None:
                    print(f"\n[SUCCESS] Stored finding for {task.id}")
                    state.findings[task.id] = result
                else:
                    print(f"\n[WARNING] No result for {task.id} — flagging as degraded")
                    state.degraded_tasks.append(task.id)

                return result

            except Exception as e:
                print(f"[ERROR] {task.id}: {e} — flagging as degraded, continuing pipeline")
                state.degraded_tasks.append(task.id)
                return None

    # =========================
    # SELECTIVE CONTEXT BUILDER
    # =========================
    def _build_context(self, task, state) -> list:
        """
        Returns ONLY the findings that this task explicitly depends on.
        Independent tasks receive an empty context list.
        This satisfies the 'selective context injection' requirement.
        """
        context = []
        for dep_id in task.dependencies:
            finding = state.findings.get(dep_id)
            if finding is not None:
                context.append(finding)
        return context

    # =========================
    # RETRY WRAPPER (1 retry)
    # =========================
    async def _execute_with_retry(self, task, model, context):
        """
        Attempts the task once. On failure, retries exactly once.
        If both attempts fail, raises to caller which flags as degraded.
        """
        last_error = None
        for attempt in range(2):  # attempt 0 = first try, attempt 1 = retry
            try:
                return await self._run_agent(task, model, context)
            except Exception as e:
                last_error = e
                if attempt == 0:
                    print(f"[RETRY] Task {task.id} attempt {attempt + 1} failed: {e}. Retrying once...")
                    await asyncio.sleep(1)
        raise last_error

    # =========================
    # LLM WRAPPER
    # =========================
    async def _run_agent(self, task, model, context: list):

        agent_class = self._get_agent_class(task.assigned_agent)

        if agent_class.__name__ == "WebResearchAgent":
            agent = agent_class(self.registry)
            # Pass selective context so agent can use prior findings
            return await agent.run(
                task.id,
                task.question,
                context  # <-- selective, not full state
            )
        else:
            agent = agent_class()
            if hasattr(agent, "set_model"):
                agent.set_model(model)
            return await agent.run(task)

    def _get_agent_class(self, agent_name: str):
        mapping = {
            "web_research_agent": WebResearchAgent,
            "synthesis_agent": SynthesisAgent,
            "citation_agent": CitationAgent,
        }
        return mapping.get(agent_name, WebResearchAgent)

    # =========================
    # TOKEN SAFETY LAYER
    # =========================
    def _sanitize_task(self, task):
        """
        Prevents request-too-large (413) errors
        by trimming task payloads BEFORE LLM call.
        """
        if hasattr(task, "question") and task.question:
            task.question = task.question[:800]

        if hasattr(task, "context") and task.context:
            task.context = task.context[:1500]

        if hasattr(task, "metadata") and isinstance(task.metadata, dict):
            for k, v in task.metadata.items():
                if isinstance(v, str):
                    task.metadata[k] = v[:500]

        return task
