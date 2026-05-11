# llm-wiki-skill

`llm-wiki-skill` is a cross-platform skill repository for installing the `llm-wiki` skill into Claude Code, GitHub Copilot, Codex, and other AI agents that understand the `SKILL.md` format.

## Features

- **Multi-platform support**: Works with Claude Code, GitHub Copilot, Codex, and other SKILL.md-compatible agents
- **Canonical single-source**: Skill logic maintained in one location, synced across all platform manifests
- **Personal knowledge base**: Build a durable, compounding wiki as plain Markdown files with cross-links, source tracking, and uncertainty markers

## Quick Install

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
llm-wiki-skill/
├── skills/llm-wiki/           # Canonical skill source
│   ├── SKILL.md               # Main skill definition
│   └── scripts/               # Helper scripts
├── .claude-plugin/            # Claude Code plugin manifests
├── .github/                   # GitHub Copilot plugin + mirrored skill
├── .agents/                   # Codex/open-agent mirrored skill
└── scripts/                   # Maintenance scripts
    ├── sync-skill-layout.sh  # Sync skill to all platform dirs
    └── verify-skill-layout.sh # Validate layout integrity
```

## What You Can Do

Once installed, the skill enables these workflows:

| Task | Description |
|------|-------------|
| **Initialize** | Bootstrap a new Markdown wiki with `SCHEMA.md`, `index.md`, `log.md`, and directory structure |
| **Ingest** | Capture sources (URLs, PDFs, notes, transcripts) into `raw/` and synthesize into linked pages |
| **Query** | Search and compile answers from accumulated wiki pages |
| **Lint** | Audit for broken links, orphan pages, missing frontmatter, and stale content |
| **Orient** | Read schema, index, and recent log before any wiki operation |

The wiki is designed for Obsidian, VS Code, and plain text tools — no proprietary format lock-in.

## Usage

Invoke the skill by describing what you want to do:

```text
/build a wiki for my research notes
/initialize a personal knowledge base in ~/wiki
/ingest these URLs into my wiki: https://example.com/article, https://example.com/paper
/add these notes to my wiki
/query my wiki about transformer architectures
/lint my wiki for broken links
/check my wiki health
/what's in my wiki about [topic]
```

The skill will automatically resolve your wiki root (defaults to `~/wiki` if not set).

## Prerequisites

- Node.js 18+ (for `npx` based install)
- Corresponding agent platform (Claude Code, Copilot, Codex, etc.)

## Maintenance

Sync the canonical skill to all platform directories:

```bash
./scripts/sync-skill-layout.sh
```

Verify layout integrity:

```bash
./scripts/verify-skill-layout.sh
```

## License

MIT License - see [LICENSE](LICENSE) for details.
