# RepoPilot Mini

> A cautious CLI coding agent for repository Q&A, code review, test generation, and patch suggestions.

[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md)

![RepoPilot Mini banner](assets/repopilot-mini-banner.svg)

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)
[![LLM](https://img.shields.io/badge/LLM-DeepSeek-0F172A?style=for-the-badge)](#)
[![Interface](https://img.shields.io/badge/Interface-CLI-111827?style=for-the-badge)](#)
[![Tests](https://img.shields.io/badge/Tests-pytest-0A7EA4?style=for-the-badge)](#)
[![Safety](https://img.shields.io/badge/Safety-Sandboxed_Tools-16A34A?style=for-the-badge)](#)

RepoPilot Mini is a learning-first AI Coding Agent built for enterprise software workflows. It is not trying to out-code general agents. Its focus is narrower: make every action inspectable, evidence-based, and safe enough to discuss in a real engineering interview.

```text
Ask code questions -> inspect files -> review risks -> generate tests -> suggest patch -> validate
```

## Highlights

| Capability | Command | What It Demonstrates |
|---|---|---|
| Repository Q&A | `ask-loop` | Multi-step agent loop with tool calls and observations |
| Code search | `search` | Evidence-first answers with file paths and line numbers |
| Code review | `review` | Structured findings with severity, category, location, and recommendation |
| Test generation | `generate-tests` | Test plan, priority cases, and pytest examples |
| Patch suggestion | `suggest-patch` | Reviewable diff, risk notes, and validation command |
| Safety guardrails | built-in | Tool whitelist, root sandbox, max steps, observation truncation |

## Why This Exists

General coding agents are powerful, but interview projects need to show engineering judgment, not just model access. RepoPilot Mini demonstrates the core system design behind coding agents:

- how tools are exposed to an LLM
- how tool calls are validated before execution
- how observations become evidence for final answers
- how review, test generation, and patch suggestion fit into a development workflow
- how safety boundaries are enforced in code rather than trusted to prompts alone

## Architecture

```mermaid
flowchart LR
    U[User Question] --> C[CLI]
    C --> R{Agent Controller}
    R -->|route| LLM[DeepSeek Router]
    LLM -->|JSON action| V[Validator]
    V -->|allowed tool| T[Local Tools]
    T --> O[Observation]
    O --> R
    R -->|enough context| A[Final Answer]

    subgraph Tools
      T1[list_files]
      T2[read_file]
      T3[search_code]
    end

    T --> T1
    T --> T2
    T --> T3
```

Core design:

- LLM makes decisions; local code enforces boundaries.
- Tools are sandboxed to the current project root.
- Every tool decision is structured JSON and validated before execution.
- Multi-step loops are bounded by `max_steps`.
- Long observations are truncated before being sent back to the model.

See [Architecture](docs/architecture.md) for the full flow.

## Screenshots

<img src="assets/demo/01-homepage.svg" alt="RepoPilot Mini README preview" width="900">

<img src="assets/demo/02-agent-loop.svg" alt="Multi-step agent loop demo" width="900">

<img src="assets/demo/03-code-review.svg" alt="Code review demo" width="900">

<img src="assets/demo/04-test-generation.svg" alt="Unit test generation demo" width="900">

<img src="assets/demo/05-patch-suggestion.svg" alt="Patch suggestion demo" width="900">

<img src="assets/demo/06-pytest.svg" alt="Pytest validation demo" width="900">

## Quick Start

Install test dependencies:

```powershell
python -m pip install -r requirements.txt
```

```powershell
cd C:\Users\86139\Desktop\AI-Coding-Agent-Study\repopilot-mini
Copy-Item .env.example .env
```

Edit `.env`:

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

Run the basic local tools:

```powershell
python -m repopilot.cli list .
python -m repopilot.cli read README.md
python -m repopilot.cli search read_file .
```

Run the agent workflows:

```powershell
python -m repopilot.cli ask-loop "How is read_file implemented?"
python -m repopilot.cli review repopilot/tools.py
python -m repopilot.cli generate-tests repopilot/tools.py
python -m repopilot.cli suggest-patch repopilot/tools.py --goal "Replace silent UTF-8 decode errors with visible replacement characters"
```

Run tests:

```powershell
python -m pytest tests --basetemp .pytest-tmp
```

Or run the project check script:

```powershell
.\scripts\check.ps1
```

## Demo Cases

### 1. Explain an Implementation

```powershell
python -m repopilot.cli ask-loop "How is read_file implemented?"
```

Expected flow:

```text
Step 1: list_files
Step 2: read_file repopilot/tools.py
Final Answer: explains path sandboxing, text checks, size checks, and read behavior
```

### 2. Review a File

```powershell
python -m repopilot.cli review repopilot/tools.py
```

Output shape:

```text
Summary
Findings
- Severity
- Category
- Location
- Issue
- Recommendation
Test Suggestions
```

### 3. Generate Tests

```powershell
python -m repopilot.cli generate-tests repopilot/tools.py
```

Output includes:

- Test plan
- Priority cases
- Pytest examples
- Notes on mocks, platform limits, and sensitive paths

### 4. Suggest a Patch

```powershell
python -m repopilot.cli suggest-patch repopilot/tools.py --goal "Replace silent UTF-8 decode errors with visible replacement characters"
```

Output includes:

- Patch goal
- Suggested diff
- Risk
- Validation

See [Demo Cases](docs/demo-cases.md) for fuller examples.

## Safety Model

RepoPilot Mini treats tools as the security boundary.

| Layer | Guardrail |
|---|---|
| Prompt | Tool rules, structured JSON, low temperature |
| Router | Whitelisted tool names |
| Validator | Required argument checks |
| Filesystem | Root sandbox, text-only files, file size limit |
| Loop | `max_steps`, recent observations only |
| Output | Tool trace, arguments, observations, final answer |

Key principle:

```text
Prompt guides the model. Code enforces safety.
```

## Project Structure

```text
repopilot-mini/
  repopilot/
    agent.py       # agent workflows, router, loop, review/test/patch prompts
    cli.py         # command-line interface
    config.py      # .env loading
    llm.py         # DeepSeek API client
    tools.py       # sandboxed file tools
  tests/
    test_tools.py  # tool-layer safety and behavior tests
  docs/
    architecture.md
    demo-cases.md
```

## Interview Positioning

RepoPilot Mini is a compact version of an enterprise AI Coding Agent:

- It supports CLI interaction.
- It can answer codebase questions with tool evidence.
- It can produce structured code review.
- It can generate unit test plans and pytest examples.
- It can suggest reviewable patches without automatically applying them.
- It demonstrates safety thinking: whitelist, sandbox, trace, max steps, validation.

Resume bullet:

> Built RepoPilot Mini, a CLI AI Coding Agent for enterprise development workflows. Implemented DeepSeek-based tool routing, multi-step agent loops, sandboxed repository tools, structured code review, unit test generation, and patch suggestion with traceable tool calls and pytest validation.

## Design References

The presentation style and feature framing were inspired by popular open-source AI agent resources:

- [Shubhamsaboo/awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps): runnable agent/RAG app catalog style
- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph): durable agent workflow framing and control-loop thinking
- [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI): agent workflow positioning and quick-start structure
- [rohitg00/ai-engineering-from-scratch](https://github.com/rohitg00/ai-engineering-from-scratch): AI engineering learning path mindset
- [WenyuChiou/awesome-agentic-ai-zh](https://github.com/WenyuChiou/awesome-agentic-ai-zh): agentic AI staged learning roadmap
