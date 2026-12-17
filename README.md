# llm-wiki-skills

[中文版](README_zh.md) | English

> Build a durable, compounding personal knowledge base as plain Markdown — works with Claude Code, Copilot, Codex, and any SKILL.md-compatible agent.

[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

### One wiki page, two ways to use it

> Visualize the data flow from a bird sighting to a cited answer and a field guide.

<a href="examples/notes/README.md">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="examples/notes/birding-dark.png">
    <img src="examples/notes/birding-light.png" alt="Field notes and a handbook feed a verified wiki page, which supports both a cited answer and a field guide." width="100%">
  </picture>
</a>

[Read the source note](examples/notes/concepts/guide.md) · [Inspect the view spec](examples/notes/visuals/birding/topic.json) · [Run the interactive example](examples/notes/README.md)

## Features

- **Multi-platform support**: Works with Claude Code, GitHub Copilot, Codex, and other SKILL.md-compatible agents
- **Canonical single-source**: Skill logic maintained in one location, synced across all platform manifests
- **Personal knowledge base**: Build a durable, compounding wiki as plain Markdown files with cross-links, source tracking, and uncertainty markers

## Architecture: Three Layers

LLM Wiki is not software — it's a working paradigm with three-layer separation:

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 3: Convention Layer (SCHEMA.md)                     │
│  Tells LLM how to maintain the wiki                      │
├─────────────────────────────────────────────────────────────┤
│  Layer 2: Persistent Knowledge Layer                      │
│  (entities/ concepts/ synthesis/ comparisons/ queries/)     │
│  LLM-owned and maintained — primary workspace             │
├─────────────────────────────────────────────────────────────┤
│  Layer 1: Raw Source Layer (raw/)                        │
│  Immutable ground truth — LLM read-only, always retained  │
└─────────────────────────────────────────────────────────────┘
```

**vs. RAG**: RAG re-discovers knowledge from scratch every query. LLM Wiki accumulates knowledge over time — the knowledge network grows continuously.

## Quick Install

### Install by chatting with your agent:

```text
install skill https://github.com/yugasun/llm-wiki-skills
```

### Claude Code

```bash
/plugin marketplace add yugasun/llm-wiki-skills
/plugin install llm-wiki-skills@llm-wiki
```

### GitHub Copilot / Other agents

```bash
npx skills install yugasun/llm-wiki-skills llm-wiki
```

## Repository Layout

```
llm-wiki-skills/
├── skills/llm-wiki/           # Canonical skill source
│   ├── SKILL.md               # Main skill definition (v1.3+)
│   ├── references/            # Templates + source adapters + ops loop
│   └── scripts/               # init / lint / new-raw / rehash
├── .claude-plugin/            # Claude Code plugin manifests
├── .github/                   # Copilot plugin + mirrored skill
└── scripts/                   # Maintenance scripts
    ├── sync-skill-layout.sh  # Sync skill to all platform dirs
    └── verify-skill-layout.sh # Validate layout integrity
```

## What You Can Do

Once installed, the skill enables these workflows:

| Task | Prompt Example | What Happens |
|------|----------------|--------------|
| **Initialize** | `initialize a wiki at ~/mywiki` | Creates `SCHEMA.md`, `index.md`, `log.md` + directory structure |
| **Ingest** | `加入 wiki：https://example.com/article` | Fetches content → saves to `raw/` → synthesizes linked page |
| **Query** | `关于 transformers 我知道什么` | Searches accumulated pages, compiles answer with sources |
| **Lint** | `lint wiki` | Runs `lint-wiki.sh` + heuristic checks (links, orphans, frontmatter) |
| **Visualize** | `可视化：温度数据流向哪里？` | [Choose a source-backed view](skills/llm-wiki/references/visualize.md) with source hashes and incremental updates. Optional renderer requires Archify, Python 3.9+, Node.js 18+ and Chrome. |
| **Weekly review** | `本周回顾` | Conflicts, open questions, high-frequency missing pages |
| **Orient** | `orient my wiki` | Reads schema, index, and recent log before any operation |

Source adapters cover blog/PDF, inbox/chat-export, git summaries, and lark/mail/meeting digests. See `skills/llm-wiki/references/source-adapters.md`.

Designed for Obsidian, VS Code, and plain text tools — no proprietary format lock-in.

## Usage

Start a conversation with your agent and describe what you need:

```text
initialize a personal knowledge base in ~/wiki
加入 wiki：https://example.com/article
关于 transformer architectures 我知道什么
lint wiki
本周回顾
```

Deterministic helpers:

```bash
bash skills/llm-wiki/scripts/init-wiki.sh ~/wiki "domain"
bash skills/llm-wiki/scripts/new-raw.sh ~/wiki inbox "note title"
bash skills/llm-wiki/scripts/lint-wiki.sh ~/wiki
```

The skill resolves wiki root in order: explicit path > `WIKI_PATH` env > `~/.llm-wiki` > current directory with required files > `~/wiki`

## One wiki, five views

Try the [fictional weather station](examples/weather) from the repository root. Read the same notes as a guided sequence (`read`), trace measurements to consumers (`flow`), inspect ownership (`tree`), review a simulated incident (`history`), or explain why missing data differs from zero (`answer`).

The agent selects a view and writes a source-backed topic specification. The CLI suggests a starting point from keywords. It compiles an existing specification and checks for changed evidence. Set `ARCHIFY_HOME` to the trusted Archify directory containing `bin/archify.mjs` before rendering.

```bash
V=skills/llm-wiki/scripts/visualize.py
python3 "$V" --suggest "温度数据流向哪里？"
python3 "$V" --wiki examples/weather flow
python3 "$V" --wiki examples/weather flow --check
```

Open `examples/weather/visuals/flow/preview/guide.html` and its evidence companion `_sources.html`. Keep previews local. They contain source excerpts.

## Prerequisites

- **Node.js 18+** — for `npx` installation or optional Archify rendering
- Any SKILL.md-compatible agent: Claude Code, GitHub Copilot, Codex, etc.

## References

- [Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) — inspiration
- [LLM Wiki Architecture](https://yugasun.com/post/llm-wiki-architecture) — detailed design

## License

MIT — see [LICENSE](LICENSE)
