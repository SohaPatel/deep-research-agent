# Deep Research Agent – Approach Document

## Problem Statement

The goal of this project is to build an automated research system that can:

1. Understand a user research query.
2. Break it into smaller research tasks.
3. Collect information from external sources.
4. Synthesize findings into a coherent report.
5. Attach verifiable citations to every claim.

The system should be modular, scalable, and capable of handling complex research questions.

---

# Design Approach

Instead of using a single prompt to perform the entire research workflow, the solution follows a multi-agent architecture.

The research process is decomposed into specialized stages:

```text
User Query
   ↓
Clarification
   ↓
Planning
   ↓
Task Execution
   ↓
Research
   ↓
Synthesis
   ↓
Citation Validation
   ↓
Report Generation
```

This separation improves maintainability and allows individual components to evolve independently.

---

# Agent-Based Architecture

The system uses specialized agents rather than a monolithic design.

## Clarification Agent

Purpose:

* Understand ambiguous queries
* Extract objectives
* Define assumptions
* Identify constraints

Output:

```python
QuerySpec
```

containing:

* objectives
* constraints
* assumptions
* audience
* timeframe

This structured representation improves downstream planning.

---

## Planner Agent

Purpose:

Convert the clarified query into smaller executable research tasks.

Example:

Research EV adoption in Europe

becomes

* Environmental impact
* Economic impact
* Infrastructure impact
* Policy impact

Each task contains:

* task id
* question
* dependencies
* assigned agent

---

## Web Research Agent

Purpose:

Gather external evidence.

Research is performed using DuckDuckGo Search.

Reason for choosing DuckDuckGo:

* Free
* No API key required
* Easy integration
* Good coverage of public web content

Each task generates:

* summary
* sources
* citations

---

## Synthesis Agent

Purpose:

Combine findings from all tasks into a single coherent report.

Responsibilities:

* remove duplication
* merge overlapping findings
* create report structure
* preserve citations

Output:

* Executive Summary
* Analysis
* Conclusion

---

# DAG-Based Execution

Task dependencies are represented using a Directed Acyclic Graph (DAG).

Example:

```text
Task A
 ├── Task B
 └── Task C
      │
      ▼
    Task D
```

Execution Order:

Level 0:

* Task A

Level 1:

* Task B
* Task C

Level 2:

* Task D

This allows independent tasks to execute concurrently.

---

# Parallel Execution Strategy

The system uses Python asyncio.

Tasks within the same DAG level are executed using:

```python
asyncio.gather(...)
```

Benefits:

* Lower latency
* Better scalability
* Efficient network utilization

This is particularly useful because research tasks are mostly I/O bound.

---

# Citation Strategy

A major design goal was ensuring traceability.

Every finding must be linked to a source.

The system uses a centralized CitationRegistry.

Responsibilities:

* Register sources
* Generate citation identifiers
* Store metadata
* Prevent duplicates

Example:

```text
[src-1]
[src-2]
[src-3]
```

---

# Citation Injection

After synthesis, inline citations are inserted into the report.

Example:

```text
EV adoption reduced emissions significantly [src-1].
```

This ensures every claim can be traced back to evidence.

---

# Citation Validation

The CitationAgent validates:

1. Used citations exist.
2. Registered citations are referenced.
3. No orphan citations exist.

Checks performed:

* Missing citations
* Orphan citations
* Citation consistency

This guarantees report integrity.

---

# LLM Abstraction Layer

The system supports multiple LLM providers through a common interface.

Implemented providers:

* Gemini
* Groq
* OpenAI
* Mock

The LLMFactory selects the active provider.

Benefits:

* Easy provider switching
* Vendor independence
* Better reliability

---

# Mock Provider

A mock provider was implemented for testing.

Purpose:

* Validate architecture
* Debug orchestration
* Test citation flow

without requiring external API calls.

This significantly speeds up development.

---

# Error Handling

Research systems frequently encounter:

* API failures
* Rate limits
* Network issues
* Parsing failures

The system supports graceful degradation.

Failed tasks are tracked separately:

```python
state.degraded_tasks
```

The report can still be generated even if some tasks fail.

---

# Why DuckDuckGo Instead of Direct Scraping

Direct scraping introduces:

* website-specific parsers
* anti-bot protections
* higher maintenance costs

DuckDuckGo provides:

* simpler implementation
* broader source discovery
* lower maintenance overhead

This was a deliberate tradeoff.

---

# Key Tradeoffs

## Chosen

* Simplicity over maximum retrieval accuracy
* Modularity over minimal code size
* Citation traceability over generation speed

## Not Implemented

* Vector databases
* Embedding search
* RAG pipelines
* Source credibility scoring
* Persistent memory

These were excluded to keep the system lightweight and focused.

---

# Future Improvements

Potential enhancements include:

* FAISS / Chroma integration
* Source quality ranking
* Multi-agent debate systems
* Human-in-the-loop verification
* Long-term memory

---

# Conclusion

The final system demonstrates a complete end-to-end research workflow using a multi-agent architecture.

Key strengths include:

* Structured task decomposition
* DAG-based execution
* Parallel research
* Citation traceability
* Modular LLM integration

The architecture is designed to be extensible and can serve as a foundation for more advanced autonomous research systems.
