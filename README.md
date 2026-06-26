# Deep Research Agent

## Overview

Deep Research Agent is a multi-agent system that automatically performs research, gathers evidence, validates citations, and generates structured reports.

The system converts a natural language query into a citation-backed research document using specialized agents and DAG-based execution.

---

## Features

* Query clarification
* Task decomposition
* DAG-based planning
* Parallel execution
* Web research
* Citation tracking
* Citation validation
* Report synthesis
* Multi-provider LLM support

---

## Supported Providers

* Gemini
* Groq
* OpenAI
* Mock Provider

---

## Project Structure

```text
deep_research_agent/

├── agents/
├── planner/
├── orchestrator/
├── models/
├── reports/
├── utils/
├── docs/
│   ├── approach_doc.md
│   ├── architecture.md
│   └── sample_output.md
│
├── main.py
├── config.py
├── requirements.txt
└── README.md
```

---

## Pipeline

```text
User Query
    ↓
Clarification Agent
    ↓
Planner Agent
    ↓
DAG Builder
    ↓
Orchestrator
    ↓
Research Agents
    ↓
Synthesis Agent
    ↓
Citation Validation
    ↓
Final Report
```

---

## Installation

Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Configuration

Configure your preferred provider in config.py:

```python
DEFAULT_PROVIDER = "groq"
```

Supported values:

```python
"groq"
"gemini"
"openai"
"mock"
```

---

## Running

Execute:

```bash
python main.py
```

---

## Output

The system generates:

* Executive Summary
* Findings
* Analysis
* Conclusion
* References

All claims are linked to validated citations.

---

## Documentation

Additional documentation is available in:

* docs/approach_doc.md
* docs/architecture.md
* docs/sample_output.md

---



