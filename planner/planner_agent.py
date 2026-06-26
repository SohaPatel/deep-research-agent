import logging
from typing import List

from models.query_spec import QuerySpec
from models.task import Task
from llm.llm_factory import LLMFactory
from agents.web_research_agent import WebResearchAgent
from utils.json_parser import safe_json_loads

logger = logging.getLogger(__name__)


class PlannerAgent:

    def __init__(self, citation_registry):
        self.llm = LLMFactory.create()
        self.citation_registry = citation_registry

        self.agent_map = {
            "web_research_agent": WebResearchAgent,
        }

    # -------------------------
    # GET AGENT INSTANCE
    # -------------------------
    def _get_agent_instance(self, agent_name: str):

        agent_class = self.agent_map.get(agent_name)

        if not agent_class:
            logger.warning(
                f"Unknown agent '{agent_name}', defaulting to WebResearchAgent"
            )
            return WebResearchAgent(self.citation_registry)

        return agent_class(self.citation_registry)

    # -------------------------
    # VALIDATION (IMPORTANT FIX)
    # -------------------------
    def validate_planner_output(self, output: dict):
        """
        Hard block clarification-style outputs.
        """
        if not isinstance(output, dict):
            raise ValueError("Planner output is not a dict")

        if "questions" in output and output["questions"]:
            raise ValueError(
                "Planner returned clarification mode instead of DAG tasks"
            )

    # -------------------------
    # MAIN PLANNER LOGIC
    # -------------------------
    async def run(self, query_spec: QuerySpec) -> List[Task]:

        query_text = (
            query_spec.clarified_query.strip()
            if query_spec.clarified_query
            else query_spec.original_query.strip()
        )

        print("\n===== QUERY SPEC RECEIVED BY PLANNER =====")
        print(query_spec)
        print("=========================================\n")

        prompt = f"""
You are an expert research planning agent.

USER RESEARCH TOPIC:

{query_text}

Your job is to break the topic into research dimensions.

CRITICAL RULES:

- Stay strictly on the user's topic.
- Never replace the topic with another topic.
- Never broaden the topic.
- Never narrow the topic.
- Preserve geography.
- Preserve timeframe.
- Preserve user intent.

CRITICAL SYSTEM MODE (NON-NEGOTIABLE):

You are operating inside a CLOSED BATCH PIPELINE.

You are STRICTLY FORBIDDEN from:
- asking questions
- requesting clarification
- producing conversational text
- returning multiple response formats
- returning anything except the final JSON task list

If the query is ambiguous:
→ assume reasonable defaults
→ continue execution without asking
→ NEVER STOP THE PIPELINE

DO NOT create tasks by year.

BAD:
- EV sales in 2020
- EV sales in 2021
- EV sales in 2022

GOOD:
- Historical overview
- Adoption trends
- Economic impact
- Environmental impact
- Infrastructure impact
- Policy impact
- Challenges
- Future outlook

Generate between 5 and 8 tasks.

Return STRICT JSON ONLY:

{{
    "tasks": [
        {{
            "id": "task-1",
            "question": "...",
            "dependencies": [],
            "assigned_agent": "web_research_agent"
        }}
    ]
}}

Objectives: NONE PROVIDED
Constraints: NONE PROVIDED
Assumptions: DEFAULT EUROPEAN UNION CONTEXT, 2020–2025
"""

        try:

            print("\n===== PLANNER PROMPT =====")
            print(prompt)
            print("=========================================\n")

            response = await self.llm.generate(prompt)

            print("\n===== RAW PLANNER RESPONSE =====")
            print(response)
            print("================================\n")

            data = safe_json_loads(response)

            # ✅ HARD GUARD AGAINST CLARIFICATION MODE
            self.validate_planner_output(data)

            raw_tasks = data.get("tasks", [])

            if not isinstance(raw_tasks, list):
                raw_tasks = []

            tasks: List[Task] = []

            for index, task_data in enumerate(raw_tasks, start=1):

                if not isinstance(task_data, dict):
                    continue

                question = task_data.get("question")

                if not question:
                    continue

                agent_name = task_data.get(
                    "assigned_agent",
                    "web_research_agent",
                )

                tasks.append(
                    Task(
                        id=task_data.get(
                            "id",
                            f"task-{index}",
                        ),
                        question=question,
                        dependencies=task_data.get(
                            "dependencies",
                            [],
                        ),
                        assigned_agent=agent_name,
                        assigned_agent_instance=self._get_agent_instance(
                            agent_name
                        ),
                    )
                )

            # -------------------------
            # FALLBACK
            # -------------------------
            if not tasks:

                logger.warning(
                    "Planner returned no tasks. Using fallback."
                )

                tasks.append(
                    Task(
                        id="task-1",
                        question=query_text,
                        dependencies=[],
                        assigned_agent="web_research_agent",
                        assigned_agent_instance=self._get_agent_instance(
                            "web_research_agent"
                        ),
                    )
                )

            return tasks

        except Exception as e:

            logger.error(f"PlannerAgent failed: {e}")

            return [
                Task(
                    id="task-1",
                    question=query_text,
                    dependencies=[],
                    assigned_agent="web_research_agent",
                    assigned_agent_instance=self._get_agent_instance(
                        "web_research_agent"
                    ),
                )
            ]