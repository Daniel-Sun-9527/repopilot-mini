# RepoPilot Mini

> リポジトリ Q&A、コードレビュー、テスト生成、パッチ提案に対応する、慎重で監査しやすい CLI AI Coding Agent。

[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md)

![RepoPilot Mini banner](assets/repopilot-mini-banner.svg)

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)
[![LLM](https://img.shields.io/badge/LLM-DeepSeek-0F172A?style=for-the-badge)](#)
[![Interface](https://img.shields.io/badge/Interface-CLI-111827?style=for-the-badge)](#)
[![Tests](https://img.shields.io/badge/Tests-pytest-0A7EA4?style=for-the-badge)](#)
[![Safety](https://img.shields.io/badge/Safety-Sandboxed_Tools-16A34A?style=for-the-badge)](#)

RepoPilot Mini は、エンタープライズ開発ワークフローを意識した学習用 AI Coding Agent です。汎用 Coding Agent と正面から競うのではなく、各アクションを追跡可能にし、回答を証拠ベースにし、ツール実行を安全境界内に収めることを重視しています。

```text
コード質問 -> ファイル調査 -> リスク検出 -> テスト生成 -> パッチ提案 -> 検証
```

## Highlights

| 機能 | コマンド | 示せること |
|---|---|---|
| リポジトリ Q&A | `ask-loop` | 複数ステップの Agent Loop、ツール呼び出し、Observation |
| コード検索 | `search` | ファイルパスと行番号つきの証拠 |
| コードレビュー | `review` | Severity、Category、Location、Recommendation を持つ構造化レビュー |
| テスト生成 | `generate-tests` | テスト計画、優先ケース、pytest 例 |
| パッチ提案 | `suggest-patch` | レビュー可能な diff、リスク、検証コマンド |
| 安全ガード | built-in | ツールホワイトリスト、ルートサンドボックス、最大ステップ、Observation 切り詰め |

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

設計方針：

- LLM は判断を行い、ローカルコードが境界を強制します。
- ツールは現在のプロジェクトルート内だけを扱います。
- ツール判断は JSON として出力され、実行前に検証されます。
- 複数ステップのループは `max_steps` で制限されます。
- 長い Observation はモデルへ戻す前に切り詰めます。

詳細は [Architecture](docs/architecture.md) を参照してください。

## Screenshots

<img src="assets/demo/01-homepage.svg" alt="RepoPilot Mini README preview" width="900">

<img src="assets/demo/02-agent-loop.svg" alt="Multi-step agent loop demo" width="900">

<img src="assets/demo/03-code-review.svg" alt="Code review demo" width="900">

<img src="assets/demo/04-test-generation.svg" alt="Unit test generation demo" width="900">

<img src="assets/demo/05-patch-suggestion.svg" alt="Patch suggestion demo" width="900">

<img src="assets/demo/06-pytest.svg" alt="Pytest validation demo" width="900">

## Quick Start

テスト依存関係をインストールします：

```powershell
python -m pip install -r requirements.txt
```

```powershell
cd C:\Users\86139\Desktop\AI-Coding-Agent-Study\repopilot-mini
Copy-Item .env.example .env
```

`.env` を編集します：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

基本ツール：

```powershell
python -m repopilot.cli list .
python -m repopilot.cli read README.md
python -m repopilot.cli search read_file .
```

Agent ワークフロー：

```powershell
python -m repopilot.cli ask-loop "read_file はどのように実装されていますか"
python -m repopilot.cli review repopilot/tools.py
python -m repopilot.cli generate-tests repopilot/tools.py
python -m repopilot.cli suggest-patch repopilot/tools.py --goal "Replace silent UTF-8 decode errors with visible replacement characters"
```

テスト：

```powershell
python -m pytest tests --basetemp .pytest-tmp
```

またはチェック用スクリプトを実行します：

```powershell
.\scripts\check.ps1
```

## Safety Model

| Layer | Guardrail |
|---|---|
| Prompt | ツール規則、構造化 JSON、低 temperature |
| Router | ツール名ホワイトリスト |
| Validator | 必須引数の検証 |
| Filesystem | ルートサンドボックス、テキストファイルのみ、ファイルサイズ制限 |
| Loop | `max_steps`、直近 Observation のみ |
| Output | ツール trace、arguments、observations、final answer |

原則：

```text
Prompt はモデルを誘導し、コードは安全性を強制する。
```

## Demo

詳しいデモは [Demo Cases](docs/demo-cases.md) を参照してください。

## Resume Bullet

> Built RepoPilot Mini, a CLI AI Coding Agent for enterprise development workflows. Implemented DeepSeek-based tool routing, multi-step agent loops, sandboxed repository tools, structured code review, unit test generation, and patch suggestion with traceable tool calls and pytest validation.
