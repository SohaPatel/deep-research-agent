# System Architecture

## High-Level Architecture

```text
User Query
     │
     ▼
Clarification Agent
     │
     ▼
Query Specification
     │
     ▼
Planner Agent
     │
     ▼
Task Graph (DAG)
     │
     ▼
DAG Builder
     │
     ▼
Execution Levels
     │
     ▼
Orchestrator
     │
     ▼
Research Agents
     │
     ▼
Findings
     │
     ▼
Synthesis Agent
     │
     ▼
Citation Injection
     │
     ▼
Citation Validation
     │
     ▼
Report Generator
     │
     ▼
Final Research Report
```

---

## Component Responsibilities

### Clarification Agent

Converts raw user queries into structured QuerySpec objects.

Outputs:

* Objectives
* Constraints
* Assumptions
* Audience
* Timeframe

---

### Planner Agent

Breaks research into smaller tasks.

Outputs:

* Task IDs
* Dependencies
* Assigned Agents

---

### DAG Builder

Creates execution levels from task dependencies.

Allows parallel execution of independent tasks.

---

### Orchestrator

Coordinates execution of all tasks.

Responsibilities:

* Execute levels sequentially
* Execute tasks within levels concurrently
* Track failures
* Aggregate findings

---

### Research Agents

Perform web research and evidence gathering.

Outputs:

* Findings
* Sources
* Citations

---

### Citation Registry

Central repository for all references.

Responsibilities:

* Register sources
* Generate citation IDs
* Validate citations

---

### Synthesis Agent

Transforms findings into a coherent report.

Produces:

* Executive Summary
* Main Findings
* Conclusion

---

### Citation Injector

Adds inline citations to synthesized text.

Example:

Climate benefits improved significantly [src-1].

---

### Report Generator

Produces final submission-ready report.

Includes:

* Content
* References
* Citations

---

## Execution Model

The system follows a DAG-based execution model.

Example:

```text
Task A
 ├── Task B
 └── Task C
      │
      ▼
    Task D
```

Execution:

Level 0 → Task A

Level 1 → Task B, Task C

Level 2 → Task D

Tasks in the same level run concurrently.

---

## Failure Handling

If a task fails:

* Failure is recorded
* Remaining tasks continue
* Final report is still generated

This enables graceful degradation.

---

## Technology Stack

* Python 3.11+
* Asyncio
* Pydantic
* OpenAI API
* Gemini API
* Groq API
* HTTPX

---

## Design Principles

* Modularity
* Scalability
* Traceability
* Fault Tolerance
* Extensibility
