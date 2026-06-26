import asyncio
import sys
import os
from datetime import datetime

from agents import (
    ClarificationAgent,
    SynthesisAgent,
    CitationAgent,
)

from planner import (
    PlannerAgent,
    DAGBuilder,
)

from orchestrator import Orchestrator
from reports import ReportGenerator
from utils.citation_injector import CitationInjector
import re
from utils.context_sanitizer import sanitize_findings
from utils.citation_registry import CitationRegistry
from utils.citation_guard import CitationGuard


# =========================
# TEE: write to both terminal and file
# =========================

class Tee:
    """Writes all stdout output to both the terminal and a log file."""

    def __init__(self, filepath):
        self.terminal = sys.stdout
        self.file = open(filepath, "w", encoding="utf-8")

    def write(self, message):
        self.terminal.write(message)
        self.file.write(message)
        self.file.flush()

    def flush(self):
        self.terminal.flush()
        self.file.flush()

    def close(self):
        self.file.close()


# =========================
# CONFIG
# =========================

TEST_MODE = False
TEST_SINGLE_TASK = False
SKIP_CLARIFICATION = False

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, f"run_{timestamp}.txt")


async def main():

    user_query = (
        "Research the impact of "
        "electric vehicle adoption "
        "in Europe between 2020 "
        "and 2025."
    )

    print("\n========== QUERY ==========\n")
    print(user_query)

    # =========================
    # 1. CLARIFICATION
    # =========================

    clarification_agent = ClarificationAgent()
    clarification = await clarification_agent.run(user_query)

    questions = clarification.get("questions", [])
    query_spec = clarification["query_spec"]

    print("\n========== CLARIFICATION QUESTIONS ==========\n")

    if questions and not SKIP_CLARIFICATION:
        print("Please answer the following questions to refine the research:\n")
        user_answers = []
        for i, q in enumerate(questions, 1):
            print(f"Q{i}: {q}")
            loop = asyncio.get_event_loop()
            answer = await loop.run_in_executor(
                None, lambda: input(f"A{i}: ").strip()
            )
            user_answers.append(f"Q: {q}\nA: {answer}")

        if user_answers:
            qa_text = "\n".join(user_answers)
            query_spec = await clarification_agent.refine(query_spec, qa_text)
    else:
        print("(Skipping clarification — using inferred defaults)")
        for q in questions:
            print("-", q)

    print("\n========== QUERY SPEC ==========\n")
    print(query_spec)

    # =========================
    # 2. PLANNING
    # =========================

    citation_registry = CitationRegistry()
    planner = PlannerAgent(citation_registry)

    tasks = await planner.run(query_spec)

    if TEST_SINGLE_TASK:
        tasks = tasks[:1]

    tasks = tasks[:3]

    print("\n========== TASKS ==========\n")
    for t in tasks:
        print(t)

    # =========================
    # 3. DAG BUILD
    # =========================

    dag_builder = DAGBuilder()
    levels = dag_builder.execution_levels(tasks)

    if TEST_SINGLE_TASK:
        levels = levels[:1]

    print("\n========== DAG LEVELS ==========\n")
    for i, level in enumerate(levels):
        print(f"Level {i}: {[t.id for t in level]}")

    # =========================
    # 4. EXECUTION
    # =========================

    orchestrator = Orchestrator()
    state = await orchestrator.run(levels)

    print("\n========== FINDINGS ==========\n")

    findings_list = list(state.findings.values())
    findings_list = findings_list[:3]

    for task_id, finding in state.findings.items():
        print(task_id)
        print(finding.summary)
        print()

    # =========================
    # 5. CITATION GENERATION
    # =========================

    citation_agent = CitationAgent()
    citations = await citation_agent.run(list(state.findings.values()))

    # =========================
    # 6. SYNTHESIS
    # =========================

    synthesis_agent = SynthesisAgent()

    if not findings_list:
        report_body = "No findings available."
    else:
        if TEST_MODE:
            print("\n⚠️ TEST_MODE=True: Skipping SynthesisAgent.\n")
            report_body = "\n\n".join(f.summary for f in findings_list)
        else:
            print("\n✅ TEST_MODE=False: Running SynthesisAgent.\n")
            trimmed_findings = CitationGuard.validate_findings(
                list(state.findings.values())
            )
            report_body = await synthesis_agent.run(
                original_query=query_spec.original_query,
                findings=trimmed_findings,
                citations=citations
            )

    # =========================
    # 7. CITATION INJECTION
    # =========================

    report_body = CitationInjector.inject(
        report_body,
        list(state.findings.values()),
    )

    # =========================
    # 8. VALIDATION
    # =========================

    citation_result = citation_agent.validate(
        text=report_body,
        citations=citations,
    )

    print("\n========== CITATION CHECK ==========\n")
    print(citation_result)

    if not citation_result["valid"]:
        print("\n⚠️ Citation mismatch detected")
        print("Orphans:", citation_result.get("orphan", []))
    else:
        print("\n✅ Zero orphaned citations — requirement met.")

    # =========================
    # 9. REPORT GENERATION
    # =========================

    report_generator = ReportGenerator()

    print("\n===== DEBUG =====")
    print("Citations generated:")
    for c in citations:
        print(c.id)

    used = sorted(set(re.findall(r"\[src-\d+\]", report_body)))
    print("\nCitations used in report:")
    for u in used:
        print(u)
    print("=================\n")

    report = report_generator.generate(
        state=state,
        synthesized_text=report_body,
        citations=citations,
    )

    print("\n========== FINAL REPORT ==========\n")
    print(report.content)

    # =========================
    # 10. DEGRADED TASKS
    # =========================

    if state.degraded_tasks:
        print("\n========== DEGRADED TASKS ==========\n")
        print("The following tasks failed after retry and were skipped:")
        for task_id in state.degraded_tasks:
            print(" -", task_id)

    print(f"\n✅ Full output saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    tee = Tee(OUTPUT_FILE)
    sys.stdout = tee

    try:
        asyncio.run(main())
    finally:
        sys.stdout = tee.terminal
        tee.close()
        print(f"\n✅ Output saved to: {OUTPUT_FILE}")
