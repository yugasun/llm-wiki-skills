#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"

required_files=(
  "README.md"
  "AGENTS.md"
  ".claude-plugin/plugin.json"
  ".claude-plugin/marketplace.json"
  ".github/plugin.json"
  "skills/llm-wiki/scripts/visualize.py"
  "skills/llm-wiki/references/visualize.md"
  "skills/llm-wiki/scripts/init-wiki.sh"
  "skills/llm-wiki/scripts/lint-wiki.sh"
  "skills/llm-wiki/scripts/new-raw.sh"
  "skills/llm-wiki/scripts/rehash-raw.sh"
  "skills/llm-wiki/references/source-adapters.md"
  "skills/llm-wiki/references/ops-loop.md"
  ".github/skills/llm-wiki/SKILL.md"
  ".github/skills/llm-wiki/scripts/init-wiki.sh"
  ".agents/skills/llm-wiki/SKILL.md"
  ".agents/skills/llm-wiki/scripts/init-wiki.sh"
)

for file in "${required_files[@]}"; do
  [[ -f "$file" ]] || {
    echo "missing file: $file" >&2
    exit 1
  }
done

diff -qr "skills/llm-wiki" ".github/skills/llm-wiki" >/dev/null || {
  echo "github mirror drifted from canonical skill directory" >&2
  exit 1
}

diff -qr "skills/llm-wiki" ".agents/skills/llm-wiki" >/dev/null || {
  echo "agents mirror drifted from canonical skill directory" >&2
  exit 1
}

grep -q "Claude Code" README.md || {
  echo "README missing Claude Code install docs" >&2
  exit 1
}

grep -q "GitHub Copilot" README.md || {
  echo "README missing Copilot install docs" >&2
  exit 1
}

grep -q "Codex" README.md || {
  echo "README missing Codex install docs" >&2
  exit 1
}

grep -q '"./skills/llm-wiki"' .claude-plugin/plugin.json || {
  echo "Claude plugin manifest missing canonical skill path" >&2
  exit 1
}

grep -q '"./.github/skills/llm-wiki"' .github/plugin.json || {
  echo "GitHub plugin manifest missing Copilot skill path" >&2
  exit 1
}

grep -q 'skills/llm-wiki/SKILL.md' AGENTS.md || {
  echo "AGENTS.md missing canonical skill reference" >&2
  exit 1
}

grep -qE '~/\.llm-wiki|\$HOME/\.llm-wiki' "skills/llm-wiki/SKILL.md" || {
  echo "SKILL.md missing remembered wiki root path guidance (~/.llm-wiki)" >&2
  exit 1
}

if ! grep -qE 'current working directory|当前目录' "skills/llm-wiki/SKILL.md"; then
  echo "SKILL.md missing current working directory / 当前目录 root guidance" >&2
  exit 1
fi

grep -q '~/wiki' "skills/llm-wiki/SKILL.md" || {
  echo "SKILL.md missing ~/wiki fallback guidance" >&2
  exit 1
}

grep -q 'init-wiki.sh' "skills/llm-wiki/SKILL.md" || {
  echo "SKILL.md missing init-wiki.sh guidance" >&2
  exit 1
}

grep -q 'lint-wiki.sh' "skills/llm-wiki/SKILL.md" || {
  echo "SKILL.md missing lint-wiki.sh guidance" >&2
  exit 1
}

echo "skill layout ok"
