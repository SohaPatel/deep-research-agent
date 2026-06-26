from agents.base_agent import BaseAgent
from llm.llm_factory import LLMFactory
from models.query_spec import QuerySpec
from utils.json_parser import safe_json_loads


class ClarificationAgent(BaseAgent):
    """
    Responsible for:
    1. Identifying ambiguities in the user query
    2. Asking 2-3 focused clarification questions
    3. Applying reasonable defaults for minor unclear parts
    4. Producing a structured QuerySpec
    5. Refining the QuerySpec after collecting user answers  ← NEW
    """

    def __init__(self):
        self.llm = LLMFactory.create()

    async def run(self, query: str) -> dict:

        prompt = f"""
User Query:
{query}

You are an expert query clarification agent.

Your job:

1. Identify the major ambiguities.
2. Ask at most 3 clarification questions.
3. Infer minor details when reasonable.
4. Make explicit assumptions if information is missing.

Produce a structured response using this JSON schema:

{{
  "questions": [],
  "clarified_query": "",
  "objectives": [],
  "constraints": [],
  "assumptions": [],
  "audience": "",
  "timeframe": ""
}}

Return JSON whenever possible.

If uncertain, prefer reasonable assumptions over leaving fields empty.
"""

        response = await self.llm.generate(
            prompt=prompt,
            system_prompt=(
                "You are an expert query clarification and reasoning agent. "
                "Provide a structured JSON response whenever possible."
            ),
        )

        print("\n========== RAW LLM RESPONSE ==========")
        print(repr(response))
        print("=====================================\n")

        if not response:
            raise ValueError("LLM returned an empty response.")

        try:
            data = safe_json_loads(response)
        except Exception as e:
            print("\n⚠️ Failed to parse JSON response:")
            print(response)
            raise ValueError(
                f"ClarificationAgent could not parse LLM response: {e}"
            )

        raw_assumptions = data.get("assumptions", [])
        assumptions = []
        for item in raw_assumptions:
            if isinstance(item, str):
                assumptions.append(item)
            elif isinstance(item, dict):
                assumptions.append(item.get("text", str(item)))

        query_spec = QuerySpec(
            original_query=query,
            clarified_query=data.get("clarified_query", ""),
            objectives=[
                obj["text"] if isinstance(obj, dict) else obj
                for obj in data.get("objectives", [])
            ],
            constraints=[
                c["text"] if isinstance(c, dict) else c
                for c in data.get("constraints", [])
            ],
            assumptions=assumptions,
            audience=data.get("audience", ""),
            timeframe=data.get("timeframe", ""),
        )

        raw_questions = data.get("questions", [])
        questions = []
        for item in raw_questions:
            if isinstance(item, str):
                questions.append(item)
            elif isinstance(item, dict):
                questions.append(item.get("text", str(item)))

        return {
            "questions": questions,
            "query_spec": query_spec,
        }

    async def refine(self, query_spec: QuerySpec, qa_text: str) -> QuerySpec:
        """
        Incorporates user answers to the clarification questions into a
        refined QuerySpec. This closes the Stage 1 loop properly.

        Args:
            query_spec: The initial QuerySpec produced by run()
            qa_text:    The Q&A pairs collected from the user, as a string
        """

        prompt = f"""
You are a query refinement agent.

Original query: {query_spec.original_query}

Initial clarified query: {query_spec.clarified_query}

The user provided the following answers to clarification questions:

{qa_text}

Using these answers, produce a refined query specification in JSON:

{{
  "clarified_query": "",
  "objectives": [],
  "constraints": [],
  "assumptions": [],
  "audience": "",
  "timeframe": ""
}}

Incorporate the user's answers directly. Do not add new questions.
Return only JSON.
"""

        response = await self.llm.generate(
            prompt=prompt,
            system_prompt=(
                "You are a query refinement agent. "
                "Return only structured JSON."
            ),
        )

        try:
            data = safe_json_loads(response)
        except Exception:
            # If refinement fails, return the original spec unchanged
            print("⚠️ ClarificationAgent.refine() failed to parse — using original spec")
            return query_spec

        return QuerySpec(
            original_query=query_spec.original_query,
            clarified_query=data.get(
                "clarified_query", query_spec.clarified_query
            ),
            objectives=[
                obj["text"] if isinstance(obj, dict) else obj
                for obj in data.get("objectives", query_spec.objectives)
            ],
            constraints=[
                c["text"] if isinstance(c, dict) else c
                for c in data.get("constraints", query_spec.constraints)
            ],
            assumptions=[
                a["text"] if isinstance(a, dict) else a
                for a in data.get("assumptions", query_spec.assumptions)
            ],
            audience=data.get("audience", query_spec.audience),
            timeframe=data.get("timeframe", query_spec.timeframe),
        )
