# Architecture

RepoPilot Mini is organized around a simple agent contract:

```text
Question -> Decision -> Tool Call -> Observation -> Next Decision -> Final Answer
```

The project intentionally keeps the system small so each engineering boundary is visible.

## Components

| Component | File | Responsibility |
|---|---|---|
| CLI | `repopilot/cli.py` | Parses commands and prints user-facing output |
| Controller | `repopilot/agent.py` | Coordinates routing, tool execution, observations, and final answers |
| LLM Client | `repopilot/llm.py` | Calls DeepSeek Chat Completions API |
| Config | `repopilot/config.py` | Loads `.env` values |
| Tools | `repopilot/tools.py` | Provides sandboxed local repository operations |
| Tests | `tests/test_tools.py` | Verifies filesystem safety and tool behavior |

## Agent Modes

### Rule-Based Mode

```powershell
python -m repopilot.cli ask "read_file 在哪里定义"
```

Flow:

```text
keyword rules -> tool call -> rule-based summary
```

This mode is useful for learning and debugging because the decision logic is explicit.

### LLM Summary Mode

```powershell
python -m repopilot.cli ask-llm "read_file 在哪里定义"
```

Flow:

```text
rule-based router -> tool call -> DeepSeek summary
```

This isolates the summarization layer.

### Full LLM Router Mode

```powershell
python -m repopilot.cli ask-full "read_file 在哪里定义"
```

Flow:

```text
DeepSeek JSON router -> validation -> tool call -> DeepSeek summary
```

DeepSeek outputs structured JSON:

```json
{
  "tool": "search_code",
  "arguments": {
    "query": "read_file",
    "path": "."
  }
}
```

The local validator rejects tools outside the whitelist.

### Multi-Step Loop Mode

```powershell
python -m repopilot.cli ask-loop "read_file 是怎么实现的"
```

Flow:

```text
for step in max_steps:
  LLM chooses tool or final answer
  validator checks action
  local tool executes
  observation is truncated and saved
```

The LLM may choose:

```json
{
  "action": "tool",
  "tool": "read_file",
  "arguments": {
    "path": "repopilot/tools.py"
  }
}
```

or:

```json
{
  "action": "final",
  "answer": "..."
}
```

## Tool Layer

Available tools:

| Tool | Purpose | Risk Level |
|---|---|---|
| `list_files` | Inspect project files | Low |
| `search_code` | Find symbols or keywords | Low |
| `read_file` | Read a known file | Medium |

Current guardrails:

- Paths are resolved inside a project root.
- Paths outside root are refused.
- Ignored directories are skipped.
- Non-text files are refused or skipped.
- Files over `MAX_FILE_SIZE_BYTES` are refused or skipped.
- Batch traversal skips unreadable files.
- Direct reads return clear errors.

## Prompt Engineering Patterns

RepoPilot Mini uses these patterns:

- Role prompting: "You are a tool router", "You are a senior code reviewer"
- Tool whitelist: only permitted tool names
- Structured output: JSON for routing, fixed headings for review/test/patch output
- Few-shot schema examples: valid JSON examples in router prompts
- Low temperature: stable routing and review output
- Evidence constraints: answer only from observations or provided file content

## Safety Principle

The LLM can propose actions, but local code decides whether those actions are allowed.

```text
LLM = judgment
Program = enforcement
Tools = real-world side effects
```

This is the core reason RepoPilot Mini keeps validators, sandboxes, and traces in ordinary Python code rather than relying on prompt instructions alone.

