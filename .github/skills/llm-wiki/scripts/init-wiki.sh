#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "usage: $0 <wiki-root> [domain]" >&2
  exit 1
fi

wiki_root="$1"
if [[ "$wiki_root" == "~" || "$wiki_root" == "~/"* ]]; then
  wiki_root="$HOME${wiki_root#\~}"
fi

domain="${2:-Personal knowledge base for research, projects, decisions, reusable workflows, and long-lived learning.}"

if [[ -e "$wiki_root/SCHEMA.md" || -e "$wiki_root/index.md" || -e "$wiki_root/log.md" ]]; then
  echo "wiki already initialized at: $wiki_root" >&2
  exit 1
fi

if [[ -d "$wiki_root" ]] && find "$wiki_root" -mindepth 1 -maxdepth 1 | grep -q .; then
  echo "wiki root is not empty: $wiki_root" >&2
  exit 1
fi

mkdir -p \
  "$wiki_root/raw/articles" \
  "$wiki_root/raw/papers" \
  "$wiki_root/raw/transcripts" \
  "$wiki_root/raw/notes" \
  "$wiki_root/raw/assets" \
  "$wiki_root/entities" \
  "$wiki_root/concepts" \
  "$wiki_root/comparisons" \
  "$wiki_root/queries" \
  "$wiki_root/synthesis" \
  "$wiki_root/_archive"

cat >"$wiki_root/SCHEMA.md" <<EOF
# Wiki Schema

## Domain

$domain

## Conventions

- File names use lowercase kebab-case.
- Every synthesized page starts with YAML frontmatter.
- Use [[wikilinks]] for internal links.
- New or updated pages should have at least two meaningful outbound links when possible.
- Add every synthesized page to index.md.
- Append every ingest, query filing, lint, archive, and schema change to log.md.
- Use provenance markers for source-backed claims when a page synthesizes multiple inputs.

## Frontmatter

\`\`\`yaml
---
title: Page Title
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: entity | concept | comparison | query | synthesis
tags: []
sources: []
confidence: high | medium | low
contested: false
contradictions: []
---
\`\`\`
EOF

cat >"$wiki_root/index.md" <<'EOF'
# Wiki Index

## Entities

## Concepts

## Comparisons

## Queries

## Synthesis
EOF

created_on="$(date +%F)"
cat >"$wiki_root/log.md" <<EOF
## [$created_on] init | Created wiki

- root: $wiki_root
- domain: $domain
- created: SCHEMA.md, index.md, log.md, raw/, entities/, concepts/, comparisons/, queries/, synthesis/, _archive/
EOF
