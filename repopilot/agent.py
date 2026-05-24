from pathlib import Path
import json
import re

from repopilot.llm import call_deepseek
from repopilot.tools import list_files, read_file, search_code


ALLOWED_TOOLS = {"list_files", "read_file", "search_code"}
MAX_OBSERVATION_CHARS = 4_000


def _extract_file_path(text: str) -> str | None:
    candidates = re.findall(r"[\w./\\-]+\.\w+", text)
    for candidate in candidates:
        if Path(candidate).exists():
            return candidate
    return None


def choose_tool(user_input: str) -> dict:
    lowered = user_input.lower()
    file_path = _extract_file_path(user_input)

    if file_path:
        return {"tool": "read_file", "arguments": {"path": file_path}}

    if any(keyword in user_input for keyword in ["项目结构", "有哪些文件", "列出文件", "文件列表"]):
        return {"tool": "list_files", "arguments": {"path": "."}}

    if any(keyword in user_input for keyword in ["在哪里", "定义", "调用", "搜索", "查找"]):
        query = _extract_query(user_input)
        return {"tool": "search_code", "arguments": {"query": query, "path": "."}}

    if any(keyword in lowered for keyword in ["structure", "files", "list"]):
        return {"tool": "list_files", "arguments": {"path": "."}}

    if any(keyword in lowered for keyword in ["where", "define", "defined", "call", "search", "find"]):
        query = _extract_query(user_input)
        return {"tool": "search_code", "arguments": {"query": query, "path": "."}}

    return {"tool": "list_files", "arguments": {"path": "."}}


def choose_tool_with_llm(user_input: str) -> dict:
    messages = [
        {
            "role": "system",
            "content": (
                "You are a tool router for a coding agent. "
                "You must choose exactly one tool from this whitelist: "
                "list_files, read_file, search_code. "
                "Return only valid JSON. Do not include markdown. Do not explain.\n\n"
                "Tool rules:\n"
                "- Use list_files when the user asks about project structure or available files.\n"
                "- Use read_file when the user provides a concrete file path.\n"
                "- Use search_code when the user asks where a function, class, variable, keyword, or symbol is defined or used.\n\n"
                "JSON schemas:\n"
                '{"tool":"list_files","arguments":{"path":"."}}\n'
                '{"tool":"read_file","arguments":{"path":"README.md"}}\n'
                '{"tool":"search_code","arguments":{"query":"read_file","path":"."}}'
            ),
        },
        {"role": "user", "content": user_input},
    ]
    raw_response = call_deepseek(messages, temperature=0)
    decision = _parse_tool_decision(raw_response)
    return _validate_tool_decision(decision)


def _parse_tool_decision(raw_response: str) -> dict:
    text = raw_response.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"LLM returned invalid JSON: {raw_response}") from error


def _validate_tool_decision(decision: dict) -> dict:
    if not isinstance(decision, dict):
        raise ValueError("Tool decision must be a JSON object.")

    tool_name = decision.get("tool")
    arguments = decision.get("arguments")

    if tool_name not in ALLOWED_TOOLS:
        raise ValueError(f"Invalid tool: {tool_name}. Allowed tools: {sorted(ALLOWED_TOOLS)}")
    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object.")

    if tool_name == "list_files":
        arguments.setdefault("path", ".")
        _require_string(arguments, "path")
        return {"tool": tool_name, "arguments": {"path": arguments["path"]}}

    if tool_name == "read_file":
        _require_string(arguments, "path")
        return {"tool": tool_name, "arguments": {"path": arguments["path"]}}

    if tool_name == "search_code":
        _require_string(arguments, "query")
        arguments.setdefault("path", ".")
        _require_string(arguments, "path")
        return {"tool": tool_name, "arguments": {"query": arguments["query"], "path": arguments["path"]}}

    raise ValueError(f"Unsupported tool: {tool_name}")


def _validate_loop_decision(decision: dict) -> dict:
    if not isinstance(decision, dict):
        raise ValueError("Loop decision must be a JSON object.")

    action = decision.get("action")
    if action == "final":
        answer = decision.get("answer")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Final decision must include a non-empty answer.")
        return {"action": "final", "answer": answer}

    if action == "tool":
        tool_decision = {
            "tool": decision.get("tool"),
            "arguments": decision.get("arguments"),
        }
        validated = _validate_tool_decision(tool_decision)
        return {"action": "tool", **validated}

    raise ValueError("Loop decision action must be either `tool` or `final`.")


def _require_string(arguments: dict, key: str) -> None:
    if key not in arguments or not isinstance(arguments[key], str) or not arguments[key].strip():
        raise ValueError(f"Tool argument `{key}` must be a non-empty string.")


def _extract_query(user_input: str) -> str:
    quoted = re.findall(r"[`'\"]([^`'\"]+)[`'\"]", user_input)
    if quoted:
        return quoted[0]

    words = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", user_input)
    if words:
        return words[-1]

    return user_input.strip()


def run_agent(user_input: str) -> str:
    decision = choose_tool(user_input)
    tool_name = decision["tool"]
    arguments = decision["arguments"]

    if tool_name == "list_files":
        result = list_files(**arguments)
    elif tool_name == "read_file":
        result = read_file(**arguments)
    elif tool_name == "search_code":
        result = search_code(**arguments)
    else:
        raise ValueError(f"Unknown tool: {tool_name}")

    return _format_response(decision, result, summarize_observation(user_input, decision, result))


def run_agent_with_llm_summary(user_input: str) -> str:
    decision = choose_tool(user_input)
    result = execute_tool(decision)
    summary = summarize_with_llm(user_input, decision, result)
    return _format_response(decision, result, summary)


def run_agent_full_llm(user_input: str) -> str:
    decision = choose_tool_with_llm(user_input)
    result = execute_tool(decision)
    summary = summarize_with_llm(user_input, decision, result)
    return _format_response(decision, result, summary)


def run_agent_loop(user_input: str, max_steps: int = 4) -> str:
    observations = []

    for step in range(1, max_steps + 1):
        decision = choose_next_action_with_llm(user_input, observations)

        if decision["action"] == "final":
            return _format_loop_response(observations, decision["answer"], reached_limit=False)

        tool_decision = {"tool": decision["tool"], "arguments": decision["arguments"]}
        result = execute_tool(tool_decision)
        observations.append(
            {
                "step": step,
                "tool": decision["tool"],
                "arguments": decision["arguments"],
                "observation": _truncate_observation(result),
            }
        )

    fallback = summarize_loop_with_llm(user_input, observations)
    return _format_loop_response(observations, fallback, reached_limit=True)


def review_file_with_llm(path: str) -> str:
    content = read_file(path)
    numbered_content = _add_line_numbers(content)
    messages = [
        {
            "role": "system",
            "content": (
                "You are a senior code reviewer for an enterprise AI coding assistant. "
                "Answer in Chinese. Review only the provided file content. "
                "Do not invent missing context. If context is insufficient, say so. "
                "Prioritize correctness, security, performance, maintainability, and test gaps. "
                "Every finding must include severity and location. "
                "Avoid generic praise. Focus on actionable issues."
            ),
        },
        {
            "role": "user",
            "content": (
                f"File: {path}\n\n"
                "请按以下格式输出代码审查报告：\n\n"
                "## Summary\n"
                "- 用 2-4 条概括整体风险。\n\n"
                "## Findings\n"
                "如果没有明确问题，写：未发现明确问题。\n"
                "否则每条按这个格式：\n"
                "- Severity: high | medium | low\n"
                "  Category: correctness | security | performance | maintainability | test\n"
                "  Location: file:line\n"
                "  Issue: 问题是什么\n"
                "  Recommendation: 如何修改\n\n"
                "## Test Suggestions\n"
                "- 给出应该补充的测试点。\n\n"
                "带行号的文件内容：\n"
                f"{numbered_content}"
            ),
        },
    ]
    return call_deepseek(messages, temperature=0.2)


def generate_tests_with_llm(path: str) -> str:
    content = read_file(path)
    numbered_content = _add_line_numbers(content)
    messages = [
        {
            "role": "system",
            "content": (
                "You are a senior test engineer for an enterprise AI coding assistant. "
                "Answer in Chinese. Generate tests only from the provided file content. "
                "Do not invent APIs that do not exist. "
                "Focus on behavior, edge cases, error paths, and security boundaries. "
                "Prefer pytest for Python files. If context is insufficient, clearly state assumptions."
            ),
        },
        {
            "role": "user",
            "content": (
                f"File: {path}\n\n"
                "请按以下格式输出单元测试方案：\n\n"
                "## Test Plan\n"
                "- 列出应该测试的函数和行为。\n\n"
                "## Priority Cases\n"
                "- high/medium/low: 测试场景和原因。\n\n"
                "## Pytest Examples\n"
                "```python\n"
                "# 给出可落地的 pytest 示例。不要使用不存在的函数。\n"
                "```\n\n"
                "## Notes\n"
                "- 写出测试前提、需要 mock 的点、不能真实访问的敏感路径。\n\n"
                "带行号的文件内容：\n"
                f"{numbered_content}"
            ),
        },
    ]
    return call_deepseek(messages, temperature=0.2)


def suggest_patch_with_llm(path: str, goal: str | None = None) -> str:
    content = read_file(path)
    numbered_content = _add_line_numbers(content)
    patch_goal = goal or (
        "Identify one small, high-value improvement from the provided file and suggest a minimal patch."
    )
    messages = [
        {
            "role": "system",
            "content": (
                "You are a cautious senior software engineer suggesting code patches. "
                "Answer in Chinese. Base the patch only on the provided file content. "
                "Do not rewrite unrelated code. Do not claim the patch has been applied. "
                "Prefer a small, reviewable diff. If no safe patch is obvious, say so."
            ),
        },
        {
            "role": "user",
            "content": (
                f"File: {path}\n"
                f"Patch goal: {patch_goal}\n\n"
                "请按以下格式输出：\n\n"
                "## Patch Goal\n"
                "- 说明这个 patch 解决什么问题。\n\n"
                "## Suggested Diff\n"
                "```diff\n"
                "--- a/path\n"
                "+++ b/path\n"
                "@@\n"
                "- old code\n"
                "+ new code\n"
                "```\n\n"
                "## Risk\n"
                "- 说明潜在风险和行为变化。\n\n"
                "## Validation\n"
                "- 给出验证命令或测试建议。\n\n"
                "带行号的文件内容：\n"
                f"{numbered_content}"
            ),
        },
    ]
    return call_deepseek(messages, temperature=0.2)


def _add_line_numbers(content: str) -> str:
    return "\n".join(f"{index:4}: {line}" for index, line in enumerate(content.splitlines(), start=1))


def choose_next_action_with_llm(user_input: str, observations: list[dict]) -> dict:
    messages = [
        {
            "role": "system",
            "content": (
                "You are the controller for a cautious coding agent. "
                "You must either call one whitelisted tool or produce the final answer. "
                "Return only valid JSON. Do not include markdown. Do not explain.\n\n"
                "Whitelisted tools: list_files, read_file, search_code.\n\n"
                "Tool rules:\n"
                "- Use list_files when you need to inspect project structure.\n"
                "- Use read_file when you know a concrete file path and need its contents.\n"
                "- Use search_code when you need to find where a symbol, function, class, or keyword appears.\n"
                "- Use final when the observations are sufficient to answer the user.\n"
                "- Do not repeat the same tool call if its observation is already available.\n\n"
                "JSON formats:\n"
                '{"action":"tool","tool":"list_files","arguments":{"path":"."}}\n'
                '{"action":"tool","tool":"read_file","arguments":{"path":"repopilot/tools.py"}}\n'
                '{"action":"tool","tool":"search_code","arguments":{"query":"read_file","path":"."}}\n'
                '{"action":"final","answer":"..."}'
            ),
        },
        {
            "role": "user",
            "content": _build_loop_context(user_input, observations),
        },
    ]
    raw_response = call_deepseek(messages, temperature=0)
    decision = _parse_tool_decision(raw_response)
    return _validate_loop_decision(decision)


def summarize_loop_with_llm(user_input: str, observations: list[dict]) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "You are RepoPilot Mini, a cautious AI coding assistant. "
                "Answer in Chinese. Base your answer only on the observations. "
                "If the observations are insufficient, say what is missing."
            ),
        },
        {"role": "user", "content": _build_loop_context(user_input, observations)},
    ]
    return call_deepseek(messages, temperature=0.2)


def _build_loop_context(user_input: str, observations: list[dict]) -> str:
    recent_observations = observations[-3:]
    lines = [f"用户问题：{user_input}", "", "历史观察："]

    if not recent_observations:
        lines.append("(none)")
    else:
        for item in recent_observations:
            lines.extend(
                [
                    f"Step {item['step']}",
                    f"Tool: {item['tool']}",
                    f"Arguments: {item['arguments']}",
                    "Observation:",
                    item["observation"],
                    "",
                ]
            )

    return "\n".join(lines)


def _truncate_observation(result) -> str:
    if isinstance(result, list):
        text = "\n".join(str(item) for item in result[:80])
    else:
        text = str(result)

    if len(text) <= MAX_OBSERVATION_CHARS:
        return text
    return text[:MAX_OBSERVATION_CHARS] + "\n...[truncated]"


def execute_tool(decision: dict):
    tool_name = decision["tool"]
    arguments = decision["arguments"]

    if tool_name == "list_files":
        return list_files(**arguments)
    if tool_name == "read_file":
        return read_file(**arguments)
    if tool_name == "search_code":
        return search_code(**arguments)
    raise ValueError(f"Unknown tool: {tool_name}")


def _format_loop_response(observations: list[dict], answer: str, reached_limit: bool) -> str:
    lines = ["Trace:"]
    if not observations:
        lines.append("(no tool calls)")
    else:
        for item in observations:
            lines.extend(
                [
                    f"Step {item['step']}: {item['tool']} {item['arguments']}",
                    "Observation:",
                    item["observation"],
                    "",
                ]
            )

    if reached_limit:
        lines.extend(["Status:", "Reached max steps. Final answer is based on available observations.", ""])

    lines.extend(["Final Answer:", answer])
    return "\n".join(lines)


def summarize_with_llm(user_input: str, decision: dict, result) -> str:
    observation = result
    if isinstance(result, list):
        observation = "\n".join(str(item) for item in result[:80])

    messages = [
        {
            "role": "system",
            "content": (
                "You are RepoPilot Mini, a cautious AI coding assistant. "
                "Answer in Chinese. Base your answer only on the provided tool observation. "
                "If the observation is insufficient, say what is missing. "
                "Mention file paths and line numbers when available."
            ),
        },
        {
            "role": "user",
            "content": (
                f"用户问题：{user_input}\n\n"
                f"工具调用：{decision['tool']}\n"
                f"工具参数：{decision['arguments']}\n\n"
                f"工具观察结果：\n{observation}"
            ),
        },
    ]
    return call_deepseek(messages)


def summarize_observation(user_input: str, decision: dict, result) -> str:
    tool_name = decision["tool"]

    if tool_name == "list_files":
        files = result
        if not files:
            return "当前目录下没有找到可读取的代码或文本文件。"
        return f"我找到了 {len(files)} 个可读取的代码或文本文件。你可以继续指定某个文件让我解释，或指定关键词让我搜索。"

    if tool_name == "read_file":
        path = decision["arguments"]["path"]
        text = str(result)
        line_count = len(text.splitlines())
        preview = "\n".join(text.splitlines()[:8])
        return (
            f"我读取了 {path}，共 {line_count} 行。下面是文件开头的简要预览：\n"
            f"{preview}"
        )

    if tool_name == "search_code":
        query = decision["arguments"]["query"]
        matches = result
        if not matches:
            return f"我没有在当前项目中找到 `{query}`。你可以换一个函数名、类名或关键词继续搜索。"
        return f"我搜索了 `{query}`，找到 {len(matches)} 处匹配。优先查看前几条结果对应的文件和行号。"

    return "工具调用已完成，但当前规则版总结器还不支持这个工具。"


def _format_response(decision: dict, result, summary: str) -> str:
    lines = [
        f"Tool: {decision['tool']}",
        f"Arguments: {decision['arguments']}",
        "",
        "Summary:",
        summary,
        "",
        "Observation:",
    ]

    if isinstance(result, list):
        if not result:
            lines.append("(no results)")
        else:
            lines.extend(str(item) for item in result)
    else:
        lines.append(str(result))

    return "\n".join(lines)
