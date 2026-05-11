#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"

source_dir="skills/llm-wiki"
github_dir=".github/skills/llm-wiki"
agents_dir=".agents/skills/llm-wiki"

[[ -f "$source_dir/SKILL.md" ]] || {
  echo "missing canonical skill: $source_dir/SKILL.md" >&2
  exit 1
}

rm -rf "$github_dir" "$agents_dir"
mkdir -p "$(dirname "$github_dir")" "$(dirname "$agents_dir")"
cp -R "$source_dir" "$github_dir"
cp -R "$source_dir" "$agents_dir"
