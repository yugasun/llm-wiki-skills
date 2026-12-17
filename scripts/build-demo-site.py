"""Build a GitHub Pages directory from the public llm-wiki self-demo only."""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
REPO = 'https://github.com/yugasun/llm-wiki-skills'
SKILL = Path('skills/llm-wiki')
DOCS = {
    'SKILL.md',
    'references/ops-loop.md',
    'references/source-adapters.md',
    'references/visualize.md',
}
NODES = {'docs', 'notes', 'repos', 'raw', 'pages', 'query', 'visual', 'review'}


def build_view(wiki, archify, site, revision, zh):
    slug = 'llm-wiki-zh' if zh else 'llm-wiki'
    view = wiki / 'visuals' / slug
    out = site / 'zh' if zh else site
    out.mkdir(exist_ok=True)
    subprocess.run(
        [
            sys.executable,
            str(wiki / SKILL / 'scripts/visualize.py'),
            '--wiki',
            str(wiki),
            '--archify',
            str(archify),
            slug,
        ],
        check=True,
    )
    manifest = json.loads((view / 'sources.json').read_text(encoding='utf-8'))
    if set(manifest['nodes']) != NODES:
        raise ValueError('Review the public demo node allowlist')
    shutil.copyfile(view / 'sources.json', out / 'sources.json')
    language = '<a href="../">English</a>' if zh else '<a href="zh/">中文</a>'
    evidence = '来源与关系' if zh else 'Evidence'
    nav = (
        '<nav class="no-print" style="text-align:center;padding:18px;font:15px system-ui">'
        f'<a href="_sources.html">{evidence}</a> · {language} · '
        f'<a href="{REPO}">GitHub</a></nav>'
    )

    def source_link(match):
        path, label, first, last = match.groups()
        return f'href="{REPO}/blob/{revision}/{path}?plain=1#L{first}-L{last}">{label}'

    for stem in sorted(NODES | {'guide', '_sources'}):
        html = (view / 'preview' / f'{stem}.html').read_text(encoding='utf-8')
        if stem == 'guide':
            html = html.replace('<footer ', nav + '<footer ', 1)
            name = 'index.html'
        else:
            html = html.replace('href="guide.html', 'href="index.html')
            html = html.replace('href="../sources.json"', 'href="sources.json"')
            html = re.sub(
                r'href="\.\./\.\./\.\./(skills/llm-wiki/[^"]+\.md)">([^<]*?L(\d+)–(\d+) ↗)',
                source_link,
                html,
            )
            if '../../../skills/' in html or '?plain=1#L' not in html:
                raise ValueError(f'Unresolved source links in {stem}')
            name = stem + '.html'
        (out / name).write_text(html, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archify', type=Path, required=True)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    site = args.output.resolve()
    site.mkdir(parents=True, exist_ok=False)
    archify = args.archify.resolve()
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    # Read only committed public inputs. Local previews and unrelated wikis never enter staging.
    with TemporaryDirectory() as tmp:
        wiki = Path(tmp)
        files = [SKILL / path for path in DOCS | {'scripts/visualize.py'}]
        files.extend(Path('visuals') / slug / 'topic.json' for slug in ('llm-wiki', 'llm-wiki-zh'))
        for rel in files:
            (wiki / rel).parent.mkdir(parents=True, exist_ok=True)
            (wiki / rel).write_bytes(
                subprocess.check_output(['git', 'show', f'{revision}:{rel.as_posix()}'], cwd=ROOT)
            )
        for zh in (False, True):
            build_view(wiki, archify, site, revision, zh)
    (site / '.nojekyll').touch()
    for filename in ('NOTICE', 'LICENSE', 'LICENSE-MIT', 'THIRD_PARTY_NOTICES.md'):
        shutil.copyfile(archify / filename, site / filename)
    with (site / 'NOTICE').open('a', encoding='utf-8') as notice:
        notice.write(
            '\nllm-wiki demo: added navigation and pinned GitHub source links for Pages.\n'
        )


if __name__ == '__main__':
    main()
