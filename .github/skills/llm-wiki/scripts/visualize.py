"""从 Wiki 阅读路径生成 Archify 工作流和带出处的导读页。"""
import argparse
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def locate(root, selector):
    path = (root / selector['path']).resolve()
    rel = path.relative_to(root)
    if path.suffix != '.md' or {'raw', 'visuals', '_archive'}.intersection(rel.parts):
        raise ValueError(f'请选择编译后的 Markdown 页面 {rel}')
    lines = path.read_text(encoding='utf-8').splitlines()
    heading = selector.get('heading')
    needle = selector.get('contains')
    if bool(heading) == bool(needle):
        raise ValueError(f'每条来源需指定唯一 heading 或 contains {selector}')
    matches = [i for i, line in enumerate(lines)
               if (line == '## ' + heading if heading else needle in line)]
    if len(matches) != 1:
        raise ValueError(f'来源缺失或有歧义，请复核 {selector}')
    start = matches[0]
    end = start + 1
    if heading:
        while end < len(lines) and not lines[end].startswith(('# ', '## ')):
            end += 1
        while end > start + 1 and not lines[end-1].strip():
            end -= 1
    excerpt = '\n'.join(lines[start:end])
    return dict(path=rel.as_posix(), section=heading or needle, lines=[start+1, end],
                sha256=digest(excerpt.encode())), excerpt


def compile_topic(root, spec):
    steps = spec['steps']
    ids = [s['id'] for s in steps]
    if len(ids) < 2 or len(set(ids)) != len(ids) or any(
            not re.fullmatch('[a-z][a-z0-9-]*', k) or k == 'guide' for k in ids):
        raise ValueError('至少两个节点，ID 需唯一且为英文小写短名，保留 guide')
    meta = dict(title=spec['title'], locale='zh-CN', quality_profile='standard',
                visual_preset='signal-flow', animation='trace', feedback_links=False,
                legend=spec.get('legend', {'mode': 'hidden'}), output='guide.html')
    ir = dict(schema_version=2, diagram_type='workflow', meta=meta,
              lanes=[dict(id='read', label='建议阅读顺序')], mainPath=ids,
              nodes=[], edges=[], cards=[])
    refs = dict(nodes={}, edges={})
    excerpts = {}
    for i, step in enumerate(steps):
        key = ids[i]
        if not step['sources']:
            raise ValueError(f'{key} 缺少来源')
        entries = [locate(root, sel) for sel in step['sources']]
        refs['nodes'][key] = [r for r, _ in entries]
        excerpts[key] = entries
        ir['nodes'].append(dict(id=key, label=step['label'], sublabel=step['question'],
                                col=i, lane='read', width=314, href=key+'.html',
                                type=step.get('type', 'backend')))
        ir['cards'].append(step['card'])
        if i:
            edge = ids[i-1] + '-to-' + key
            if edge in refs['edges']:
                raise ValueError('边 ID 冲突，请调整节点短名')
            ir['edges'].append({'id': edge, 'from': ids[i-1], 'to': key, 'variant': 'emphasis'})
            source, _ = locate(root, step['via'])
            refs['edges'][edge] = dict(kind='建议阅读顺序', source=source)
    return ir, refs, excerpts


def page(root, folder, step, entries):
    def link(ref):
        dest = os.path.relpath(root / ref['path'], folder)
        a, b = ref['lines']
        from urllib.parse import quote
        return f'<a href="{quote(dest)}">{escape(ref["path"])} · L{a}–{b} ↗</a>'
    sections = ''.join(f'<section>{link(r)}<pre>{escape(txt)}</pre></section>'
                       for r, txt in entries)
    via = ''
    if 'via' in step:
        r, _ = locate(root, step['via'])
        via = '<p>阅读顺序依据　' + link(r) + '</p>'
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(step['label'])} · Wiki</title>
<style>body{{background:#f2f7fa;color:#163044;max-width:800px;margin:5vh auto;padding:0 5vw;font:16px/1.8 system-ui;overflow-wrap:anywhere}}
a,small{{color:#007579;text-underline-offset:5px}}h1{{line-height:1.35}}
article{{background:white;padding:22px;border-left:4px solid #11998d;font-size:18px}}
section{{margin:32px 0}}pre{{font:inherit;white-space:pre-wrap}}</style>
<nav><a href="guide.html">← 建议阅读顺序</a>　<a href="../sources.json">来源映射</a></nav>
<h1>{escape(step['question'])}</h1><article><small>导读 · {escape(step['label'])}</small>
<br>{escape(step['note'])}</article>{via}<h2>原文摘录</h2>{sections}
<a href="guide.html">回到导读图 ↑</a></html>""".encode()


def run(folder, args):
    root = folder.parent.parent
    out = folder / 'preview'
    if out.is_symlink():
        raise ValueError('preview 不能是符号链接')
    spec = read(folder/'topic.json')
    ir, refs, excerpts = compile_topic(root, spec)
    manifest = folder/'sources.json'
    old = read(manifest) if manifest.exists() else {}
    review = []
    for kind in ('nodes', 'edges'):
        for key, value in refs[kind].items():
            previous = old.get(kind, {}).get(key)
            def evidence(item):
                rows = item if kind == 'nodes' else [item['source']]
                return [(r['path'], r['section'], r['sha256']) for r in rows]
            if old and (not previous or evidence(previous) != evidence(value)):
                review.append(key)
    token = digest(encode([spec, refs]))
    if review and args.reviewed != token:
        print(folder.name, '待复核', *review, '--reviewed', token)
        return 2
    cli = args.archify.expanduser().resolve() if args.archify else None
    pkg = cli/'package.json' if cli else None
    renderer = old.get('renderer', '')
    if pkg and pkg.is_file():
        renderer = 'archify@' + read(pkg)['version']
    payload = encode(ir)
    graph = out/'guide.html'
    render = (old.get('ir_sha256') != digest(payload) or old.get('renderer') != renderer
              or not graph.exists() or old.get('html_sha256') != digest(graph.read_bytes()))
    files = {folder/'guide.workflow.json': payload}
    for step in spec['steps']:
        key = step['id']
        files[out/(key+'.html')] = page(root, out, step, excerpts[key])
    changed = {p: data for p, data in files.items() if not p.exists() or p.read_bytes() != data}
    obsolete = [out/(k+'.html') for k in old.get('nodes', {}) if k not in refs['nodes']
                and re.fullmatch('[a-z][a-z0-9-]*', k) and k != 'guide']
    refs.update(renderer=renderer, ir_sha256=digest(payload), topic_sha256=digest(encode(spec)),
                html_sha256=old.get('html_sha256'), hash='SHA-256, UTF-8, LF, no final newline, lines 1-based inclusive')
    if not render and not changed and not obsolete and refs == old:
        print(folder.name, '无变化')
        return 0
    print(folder.name, '重绘主图' if render else '复用主图', '更新来源映射', *[p.name for p in changed])
    if args.check:
        return 1
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        if render:
            if not cli:
                raise ValueError('请用 ARCHIFY_HOME 或 --archify 指定可信 Archify 安装目录')
            entry = cli/'bin/archify.mjs'
            if not entry.is_file() or not pkg.exists():
                raise ValueError('找不到 Archify，请用 --archify 指向含 bin/archify.mjs 的目录')
            candidate = stage/'guide.workflow.json'
            candidate.write_bytes(payload)
            result = subprocess.run(['node', str(entry), 'finalize', 'workflow', str(candidate),
                                     str(stage/'guide.html'), '--quality', 'standard', '--json'],
                                    capture_output=True, text=True)
            if result.returncode or json.loads(result.stdout).get('status') != 'pass':
                raise ValueError(result.stdout + result.stderr)
            changed[graph] = (stage/'guide.html').read_bytes()
            refs['html_sha256'] = digest(changed[graph])
        _, current, _ = compile_topic(root, spec)
        if read(folder/'topic.json') != spec or any(current[k] != refs[k] for k in current):
            raise ValueError('生成期间来源发生变化，请重新运行')
        changed[manifest] = encode(refs)
        for path, data in changed.items():
            temp = stage/path.name
            temp.write_bytes(data)
            temp.replace(path)
        for path in obsolete:
            path.unlink(missing_ok=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('topic', help='主题短名、完整标题或 --check 时的 all')
    parser.add_argument('--wiki', type=Path, required=True)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--reviewed', help='复核后填写本次变更指纹')
    parser.add_argument('--archify', type=Path, default=os.getenv('ARCHIFY_HOME') or None)
    args = parser.parse_args()
    base = args.wiki.expanduser().resolve()/'visuals'
    if base.is_symlink() or not base.parent.is_dir():
        parser.error('Wiki 根必须存在，visuals 不能是符号链接')
    folders = [p.parent for p in sorted(base.glob('*/topic.json')) if not p.parent.is_symlink() and not p.is_symlink()]
    if args.topic != 'all' or not args.check:
        folders = [f for f in folders if args.topic == f.name or
                   args.topic.rstrip('？?') == read(f/'topic.json')['title'].rstrip('？?')]
        if len(folders) != 1:
            parser.error('主题缺失或重名，请按 references/visualize.md 建立 topic.json 或使用唯一短名')
    status = 0
    for folder in folders:
        try:
            status = max(status, run(folder, args))
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(folder.name, error, file=sys.stderr)
            status = 3
    return status


if __name__ == '__main__':
    sys.exit(main())
