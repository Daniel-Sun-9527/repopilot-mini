from __future__ import annotations

import html
import subprocess
import textwrap
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / "assets" / "demo"


DEMOS = [
    {
        "file": "02-agent-loop.svg",
        "title": "Multi-step Agent Loop",
        "command": 'python -m repopilot.cli ask-loop "How is read_file implemented?"',
        "lines": 32,
    },
    {
        "file": "03-code-review.svg",
        "title": "Structured Code Review",
        "command": "python -m repopilot.cli review repopilot/tools.py",
        "lines": 34,
    },
    {
        "file": "04-test-generation.svg",
        "title": "Unit Test Generation",
        "command": "python -m repopilot.cli generate-tests repopilot/tools.py",
        "lines": 34,
    },
    {
        "file": "05-patch-suggestion.svg",
        "title": "Patch Suggestion",
        "command": (
            'python -m repopilot.cli suggest-patch repopilot/tools.py '
            '--goal "Replace silent UTF-8 decode errors with visible replacement characters"'
        ),
        "lines": 34,
    },
    {
        "file": "06-pytest.svg",
        "title": "Validation",
        "command": "python -m pytest tests --basetemp .pytest-tmp",
        "lines": 18,
    },
]


def run_command(command: str) -> str:
    result = subprocess.run(
        command,
        cwd=ROOT,
        shell=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=180,
    )
    return result.stdout.strip()


def shorten(text: str, max_lines: int) -> list[str]:
    lines = text.splitlines()
    if len(lines) <= max_lines:
        return lines
    keep_head = max_lines - 4
    return lines[:keep_head] + ["", "... output truncated for README screenshot ...", ""] + lines[-2:]


def wrap_line(line: str, width: int = 98) -> list[str]:
    if not line:
        return [""]
    wrapped = textwrap.wrap(line, width=width, replace_whitespace=False, drop_whitespace=False)
    return wrapped or [""]


def render_terminal_svg(title: str, command: str, output: str, filename: str, max_lines: int) -> None:
    body_lines: list[str] = [f"$ {command}", ""]
    for line in shorten(output, max_lines):
        body_lines.extend(wrap_line(line))

    line_height = 22
    width = 1280
    padding_x = 36
    header_h = 74
    height = header_h + 34 + line_height * len(body_lines)
    height = max(360, min(height, 980))

    visible_count = max(1, int((height - header_h - 34) / line_height))
    body_lines = body_lines[:visible_count]

    y = header_h + 36
    text_nodes = []
    for line in body_lines:
        escaped = html.escape(line)
        fill = "#D1D5DB"
        if line.startswith("$ "):
            fill = "#93C5FD"
        elif "passed" in line.lower() or "Final Answer" in line:
            fill = "#BBF7D0"
        elif "Severity" in line or "Risk" in line or "Validation" in line:
            fill = "#FDE68A"
        elif line.startswith("##") or line.startswith("Trace:"):
            fill = "#F8FAFC"
        text_nodes.append(f'<text x="{padding_x}" y="{y}" class="mono" font-size="17" fill="{fill}">{escaped}</text>')
        y += line_height

    svg = f"""<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="{width}" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#07111F"/>
      <stop offset="1" stop-color="#111827"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace; }}
      .sans {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
    </style>
  </defs>
  <rect width="{width}" height="{height}" rx="26" fill="url(#bg)"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="25" stroke="#334155" stroke-width="2"/>
  <rect x="0" y="0" width="{width}" height="74" rx="26" fill="#0F172A"/>
  <circle cx="38" cy="37" r="8" fill="#F87171"/>
  <circle cx="64" cy="37" r="8" fill="#FBBF24"/>
  <circle cx="90" cy="37" r="8" fill="#34D399"/>
  <text x="126" y="44" class="sans" font-size="22" font-weight="800" fill="#F8FAFC">{html.escape(title)}</text>
  <text x="{width - 238}" y="44" class="sans" font-size="14" font-weight="700" fill="#94A3B8">RepoPilot Mini Demo</text>
  {''.join(text_nodes)}
</svg>
"""
    (DEMO_DIR / filename).write_text(svg, encoding="utf-8")


def render_homepage_svg() -> None:
    svg = """<svg width="1280" height="720" viewBox="0 0 1280 720" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect width="1280" height="720" fill="#F8FAFC"/>
  <rect x="56" y="48" width="1168" height="624" rx="28" fill="#FFFFFF" stroke="#E2E8F0"/>
  <text x="96" y="112" font-family="Inter, Arial, sans-serif" font-size="54" font-weight="800" fill="#0F172A">RepoPilot Mini</text>
  <text x="98" y="154" font-family="Inter, Arial, sans-serif" font-size="22" fill="#475569">A cautious CLI coding agent for repository Q&amp;A, code review, test generation, and patch suggestions.</text>
  <image x="96" y="190" width="1088" height="544" href="../repopilot-mini-banner.svg" preserveAspectRatio="xMidYMid meet"/>
  <g transform="translate(96 590)">
    <rect width="176" height="44" rx="22" fill="#DBEAFE"/>
    <text x="24" y="29" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="800" fill="#1D4ED8">ask-loop</text>
    <rect x="196" width="176" height="44" rx="22" fill="#DCFCE7"/>
    <text x="220" y="29" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="800" fill="#15803D">review</text>
    <rect x="392" width="176" height="44" rx="22" fill="#FEF3C7"/>
    <text x="416" y="29" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="800" fill="#B45309">generate-tests</text>
    <rect x="588" width="176" height="44" rx="22" fill="#E0E7FF"/>
    <text x="612" y="29" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="800" fill="#4338CA">suggest-patch</text>
  </g>
</svg>
"""
    (DEMO_DIR / "01-homepage.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    render_homepage_svg()
    for demo in DEMOS:
        output = run_command(demo["command"])
        render_terminal_svg(demo["title"], demo["command"], output, demo["file"], demo["lines"])


if __name__ == "__main__":
    main()
