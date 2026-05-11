# llm-wiki-skill

`llm-wiki-skill` is a cross-platform skill repository for installing the `llm-wiki` skill into Claude Code, GitHub Copilot, Codex, and other AI agents that understand the `SKILL.md` format.

## Features

- **Multi-platform support**: Works with Claude Code, GitHub Copilot, Codex, and other SKILL.md-compatible agents
- **Canonical single-source**: Skill logic maintained in one location, synced across all platform manifests
- **Wiki integration**: Enables knowledge base management including spaces, members, and document nodes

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

## Available Commands

Once installed, the skill provides wiki management commands:

| Command | Description |
|---------|-------------|
| `wiki +create` | Create a new wiki space |
| `wiki +fetch` | Fetch wiki content |
| `wiki +update` | Update wiki documents |
| `wiki +members` | Manage space members |
| `wiki +nodes` | Manage node hierarchy |

Run `help` within any command for detailed usage.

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
