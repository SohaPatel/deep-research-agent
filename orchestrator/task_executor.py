import asyncio
import logging
from typing import Tuple, Optional, List

from models import Task, Finding

print("USING TASK_EXECUTOR.PY")

logger = logging.getLogger(__name__)


# -------------------------
# SOURCE VALIDATION
# -------------------------
def is_valid_source(url: str) -> bool:
    bad_domains = [
        "google.com",
        "vk.com",
        "facebook.com",
        "youtube.com",
        "tiktok.com",
        "reddit.com",
    ]

    return not any(bad in url for bad in bad_domains)


class TaskExecutor:
    """
    Executes a single research task using its assigned agent.

    Responsibilities:
    - Execute agent
    - Handle retry (1 retry)
    - Timeout protection
    - Post-processing (citation filtering)
    - Graceful failure handling
    """

    def __init__(self):
        pass

    async def execute(
        self,
        task: Task,
        context: List[Finding],
    ) -> Tuple[Optional[Finding], bool]:

        retries = 1
        agent = task.assigned_agent_instance

        if not agent:
            raise ValueError(
                f"No agent instance attached to task {task.id}"
            )

        last_error = None

        for attempt in range(retries + 1):
            try:
                logger.info(f"Executing task={task.id}: {task.question}")

                logger.info(
                    f"Task {task.id} context from: {[f.task_id for f in context]}"
                )

                # -------------------------
                # AGENT EXECUTION
                # -------------------------
                result: Finding = await asyncio.wait_for(
                    agent.run(
                        task.id,
                        task.question,
                        context,
                    ),
                    timeout=30,
                )

                if not result:
                    raise ValueError("Empty result returned from agent")

                # -------------------------
                # CITATION SANITIZATION
                # -------------------------
                if hasattr(result, "citations") and result.citations:

                    filtered_citations = []

                    for c in result.citations:

                        url = getattr(c, "url", "") if c else ""

                        if is_valid_source(url):
                            filtered_citations.append(c)

                    result.citations = filtered_citations

                return result, False

            except Exception as e:
                last_error = e

                logger.warning(
                    f"Task {task.id} failed (attempt {attempt + 1}): {e}"
                )

                if attempt == retries:
                    logger.error(
                        f"Task {task.id} permanently failed after retries: {last_error}"
                    )
                    return None, True

                await asyncio.sleep(1)

        # fallback (should never reach here)
        logger.error(f"Task {task.id} failed unexpectedly: {last_error}")
        return None, True