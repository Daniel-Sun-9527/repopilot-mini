# RepoPilot Mini

> 저장소 Q&A, 코드 리뷰, 테스트 생성, 패치 제안을 위한 신중하고 감사 가능한 CLI AI Coding Agent.

[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md)

![RepoPilot Mini banner](assets/repopilot-mini-banner.svg)

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)
[![LLM](https://img.shields.io/badge/LLM-DeepSeek-0F172A?style=for-the-badge)](#)
[![Interface](https://img.shields.io/badge/Interface-CLI-111827?style=for-the-badge)](#)
[![Tests](https://img.shields.io/badge/Tests-pytest-0A7EA4?style=for-the-badge)](#)
[![Safety](https://img.shields.io/badge/Safety-Sandboxed_Tools-16A34A?style=for-the-badge)](#)

RepoPilot Mini는 엔터프라이즈 개발 워크플로를 염두에 둔 학습용 AI Coding Agent입니다. 범용 Coding Agent와 모델 성능으로 경쟁하기보다는, 모든 동작을 추적 가능하게 만들고, 답변을 증거 기반으로 구성하며, 도구 실행을 안전한 경계 안에 두는 데 집중합니다.

```text
코드 질문 -> 파일 조사 -> 위험 검토 -> 테스트 생성 -> 패치 제안 -> 검증
```

## Highlights

| 기능 | 명령어 | 보여주는 것 |
|---|---|---|
| 저장소 Q&A | `ask-loop` | 다중 단계 Agent Loop, 도구 호출, Observation |
| 코드 검색 | `search` | 파일 경로와 라인 번호가 있는 증거 |
| 코드 리뷰 | `review` | severity, category, location, recommendation 기반 구조화 리뷰 |
| 테스트 생성 | `generate-tests` | 테스트 계획, 우선순위 케이스, pytest 예시 |
| 패치 제안 | `suggest-patch` | 리뷰 가능한 diff, 위험 설명, 검증 명령 |
| 안전 장치 | built-in | 도구 화이트리스트, 루트 샌드박스, 최대 단계, Observation 제한 |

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
```

핵심 설계:

- LLM은 판단하고, 로컬 코드는 경계를 강제합니다.
- 도구는 현재 프로젝트 루트 안에서만 동작합니다.
- 모든 도구 결정은 구조화된 JSON이며 실행 전 검증됩니다.
- 다중 단계 루프는 `max_steps`로 제한됩니다.
- 긴 Observation은 모델에 다시 전달되기 전에 잘립니다.

자세한 내용은 [Architecture](docs/architecture.md)를 참고하세요.

## Screenshots

<img src="assets/demo/01-homepage.svg" alt="RepoPilot Mini README preview" width="900">

<img src="assets/demo/02-agent-loop.svg" alt="Multi-step agent loop demo" width="900">

<img src="assets/demo/03-code-review.svg" alt="Code review demo" width="900">

<img src="assets/demo/04-test-generation.svg" alt="Unit test generation demo" width="900">

<img src="assets/demo/05-patch-suggestion.svg" alt="Patch suggestion demo" width="900">

<img src="assets/demo/06-pytest.svg" alt="Pytest validation demo" width="900">

## Quick Start

테스트 의존성을 설치합니다:

```powershell
python -m pip install -r requirements.txt
```

```powershell
cd C:\Users\86139\Desktop\AI-Coding-Agent-Study\repopilot-mini
Copy-Item .env.example .env
```

`.env` 수정:

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

기본 로컬 도구:

```powershell
python -m repopilot.cli list .
python -m repopilot.cli read README.md
python -m repopilot.cli search read_file .
```

Agent 워크플로:

```powershell
python -m repopilot.cli ask-loop "read_file 구현 방식을 설명해줘"
python -m repopilot.cli review repopilot/tools.py
python -m repopilot.cli generate-tests repopilot/tools.py
python -m repopilot.cli suggest-patch repopilot/tools.py --goal "Replace silent UTF-8 decode errors with visible replacement characters"
```

테스트 실행:

```powershell
python -m pytest tests --basetemp .pytest-tmp
```

또는 체크 스크립트를 실행합니다:

```powershell
.\scripts\check.ps1
```

## Safety Model

| Layer | Guardrail |
|---|---|
| Prompt | 도구 규칙, 구조화 JSON, 낮은 temperature |
| Router | 도구 이름 화이트리스트 |
| Validator | 필수 인자 검증 |
| Filesystem | 루트 샌드박스, 텍스트 파일만 허용, 파일 크기 제한 |
| Loop | `max_steps`, 최근 Observation만 유지 |
| Output | 도구 trace, arguments, observations, final answer |

원칙:

```text
Prompt는 모델을 유도하고, 코드는 안전을 강제한다.
```

## Demo

자세한 데모는 [Demo Cases](docs/demo-cases.md)를 참고하세요.

## Resume Bullet

> Built RepoPilot Mini, a CLI AI Coding Agent for enterprise development workflows. Implemented DeepSeek-based tool routing, multi-step agent loops, sandboxed repository tools, structured code review, unit test generation, and patch suggestion with traceable tool calls and pytest validation.
