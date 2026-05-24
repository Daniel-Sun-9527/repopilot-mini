# Demo Cases

Use these demos to present RepoPilot Mini in a README walkthrough, project demo, or engineering review.

## Demo 1: Repository Question Answering

Command:

```powershell
python -m repopilot.cli ask-loop "read_file 是怎么实现的"
```

Expected trace:

```text
Step 1: list_files {'path': '.'}
Step 2: read_file {'path': 'repopilot/tools.py'}
Final Answer: explains read_file implementation
```

What to say:

> This shows a multi-step agent loop. The model first inspects the repository, then reads the relevant implementation file, then answers from observed code instead of guessing.

## Demo 2: Code Review

Command:

```powershell
python -m repopilot.cli review repopilot/tools.py
```

Output shape:

```text
## Summary
## Findings
- Severity: high | medium | low
  Category: correctness | security | performance | maintainability | test
  Location: file:line
  Issue: ...
  Recommendation: ...
## Test Suggestions
```

What to say:

> The review prompt forces severity, category, location, and recommendation. This turns a generic LLM critique into something closer to a real code review comment.

## Demo 3: Unit Test Generation

Command:

```powershell
python -m repopilot.cli generate-tests repopilot/tools.py
```

Output shape:

```text
## Test Plan
## Priority Cases
## Pytest Examples
## Notes
```

Follow-up validation:

```powershell
python -m pytest tests --basetemp .pytest-tmp
```

What to say:

> The agent does not only generate happy-path tests. It identifies boundary cases like path traversal, non-text files, large files, ignored directories, and evidence formatting.

## Demo 4: Patch Suggestion

Command:

```powershell
python -m repopilot.cli suggest-patch repopilot/tools.py --goal "Replace silent UTF-8 decode errors with visible replacement characters"
```

Output shape:

```text
## Patch Goal
## Suggested Diff
## Risk
## Validation
```

What to say:

> This is intentionally suggest-only. The agent produces a reviewable diff, explains risk, and gives a validation command, but it does not write files automatically.

## Demo 5: Safety Guardrail

Command:

```powershell
python -m repopilot.cli read ..\02-主动回忆题与答题记录.md
```

Expected output:

```text
Error: Refusing to access path outside project root
```

What to say:

> The model is not trusted with unrestricted filesystem access. Tools enforce a root sandbox in code.

## Demo Narrative

Use this sequence:

1. Start with `ask-loop` to show multi-step reasoning.
2. Run `review` to show code quality analysis.
3. Run `generate-tests` to show test planning.
4. Run pytest to prove validation.
5. Run `suggest-patch` to show safe change proposals.
6. Run the outside-root read command to show safety constraints.

One-sentence pitch:

> RepoPilot Mini is a compact AI Coding Agent that turns repository inspection, review, test generation, and patch suggestion into a traceable CLI workflow with explicit safety boundaries.
