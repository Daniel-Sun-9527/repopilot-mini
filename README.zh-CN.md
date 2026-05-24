# RepoPilot Mini

> 一个谨慎、可审计的 CLI AI Coding Agent，用于代码仓库问答、代码审查、单测生成和补丁建议。

[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md)

![RepoPilot Mini 展示图](assets/repopilot-mini-banner.svg)

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)
[![LLM](https://img.shields.io/badge/LLM-DeepSeek-0F172A?style=for-the-badge)](#)
[![Interface](https://img.shields.io/badge/Interface-CLI-111827?style=for-the-badge)](#)
[![Tests](https://img.shields.io/badge/Tests-pytest-0A7EA4?style=for-the-badge)](#)
[![Safety](https://img.shields.io/badge/Safety-Sandboxed_Tools-16A34A?style=for-the-badge)](#)

RepoPilot Mini 是一个学习导向的 AI Coding Agent 项目，面向企业研发流程。它不追求和通用 Coding Agent 拼模型能力，而是强调动作可追踪、回答有证据、工具调用有边界，适合用于求职项目展示和面试讲解。

```text
代码问答 -> 检查文件 -> 发现风险 -> 生成测试 -> 建议补丁 -> 验证结果
```

## 功能亮点

| 能力 | 命令 | 展示价值 |
|---|---|---|
| 仓库问答 | `ask-loop` | 多步 Agent Loop、工具调用和 Observation |
| 代码搜索 | `search` | 带文件路径和行号的证据链 |
| 代码审查 | `review` | 带严重等级、类别、位置和建议的结构化 review |
| 单测生成 | `generate-tests` | 测试计划、优先级场景和 pytest 示例 |
| 补丁建议 | `suggest-patch` | 可审查 diff、风险说明和验证命令 |
| 安全边界 | 内置 | 工具白名单、项目根目录沙箱、最大步数、Observation 截断 |

## 为什么做这个项目

很多通用 Coding Agent 很强，但求职项目更需要展示工程判断力。RepoPilot Mini 重点展示：

- 如何把工具暴露给 LLM
- 如何在执行前校验工具调用
- 如何把 Observation 变成最终答案的证据
- 如何把 review、测试生成、patch 建议串成研发流程
- 如何把安全边界写进代码，而不是只依赖 prompt

## 架构

```mermaid
flowchart LR
    U[用户问题] --> C[CLI]
    C --> R{Agent 控制器}
    R -->|路由| LLM[DeepSeek Router]
    LLM -->|JSON action| V[校验器]
    V -->|允许的工具| T[本地工具]
    T --> O[Observation]
    O --> R
    R -->|信息足够| A[最终回答]
```

核心设计：

- LLM 负责判断，本地代码负责执行和约束。
- 工具只能访问当前项目根目录。
- 所有工具决策都必须是结构化 JSON，并在执行前校验。
- 多步循环受 `max_steps` 限制。
- 长 Observation 会被截断后再传回模型。

详见 [架构说明](docs/architecture.md)。

## 演示截图

<img src="assets/demo/01-homepage.svg" alt="RepoPilot Mini README 预览" width="900">

<img src="assets/demo/02-agent-loop.svg" alt="多步 Agent Loop 演示" width="900">

<img src="assets/demo/03-code-review.svg" alt="代码审查演示" width="900">

<img src="assets/demo/04-test-generation.svg" alt="单测生成演示" width="900">

<img src="assets/demo/05-patch-suggestion.svg" alt="补丁建议演示" width="900">

<img src="assets/demo/06-pytest.svg" alt="pytest 验证演示" width="900">

## 快速开始

安装测试依赖：

```powershell
python -m pip install -r requirements.txt
```

```powershell
cd C:\Users\86139\Desktop\AI-Coding-Agent-Study\repopilot-mini
Copy-Item .env.example .env
```

编辑 `.env`：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

运行本地工具：

```powershell
python -m repopilot.cli list .
python -m repopilot.cli read README.md
python -m repopilot.cli search read_file .
```

运行 Agent 工作流：

```powershell
python -m repopilot.cli ask-loop "read_file 是怎么实现的"
python -m repopilot.cli review repopilot/tools.py
python -m repopilot.cli generate-tests repopilot/tools.py
python -m repopilot.cli suggest-patch repopilot/tools.py --goal "Replace silent UTF-8 decode errors with visible replacement characters"
```

运行测试：

```powershell
python -m pytest tests --basetemp .pytest-tmp
```

也可以运行自检脚本：

```powershell
.\scripts\check.ps1
```

## Demo

详见 [Demo Cases](docs/demo-cases.md)。

推荐展示顺序：

1. `ask-loop` 展示多步 Agent Loop。
2. `review` 展示代码质量分析。
3. `generate-tests` 展示单测计划。
4. `pytest` 展示验证闭环。
5. `suggest-patch` 展示安全的补丁建议。
6. 访问项目外文件，展示 root sandbox。

## 安全模型

| 层级 | 防护 |
|---|---|
| Prompt | 工具规则、结构化 JSON、低 temperature |
| Router | 工具名白名单 |
| Validator | 参数校验 |
| Filesystem | 项目根目录沙箱、只读文本文件、文件大小限制 |
| Loop | `max_steps`、只保留最近 Observation |
| Output | 工具轨迹、参数、Observation、最终回答 |

关键原则：

```text
Prompt 引导模型，代码兜底安全。
```

## 项目结构

```text
repopilot-mini/
  repopilot/
    agent.py       # Agent 工作流、router、loop、review/test/patch prompt
    cli.py         # 命令行入口
    config.py      # .env 加载
    llm.py         # DeepSeek API client
    tools.py       # 带沙箱的本地文件工具
  tests/
    test_tools.py
  docs/
    architecture.md
    demo-cases.md
```

## 简历描述

> 实现 RepoPilot Mini，一个面向企业研发流程的 CLI AI Coding Agent。基于 DeepSeek 构建工具路由、多步 Agent Loop、项目根目录沙箱工具、结构化代码审查、单测生成和补丁建议，并通过工具调用轨迹和 pytest 验证形成可审计闭环。
