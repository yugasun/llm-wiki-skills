"""从 Wiki 生成可追溯的 Archify 视图。"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path
from urllib.parse import quote


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def locate(root, selector):
    raw_path = Path(selector['path'])
    if raw_path.is_absolute() or '..' in raw_path.parts:
        raise ValueError('来源必须用 Wiki 内的相对路径')
    path = (root / raw_path).resolve()
    rel = path.relative_to(root)
    if path.suffix != '.md' or {'raw', 'visuals', '_archive'}.intersection(
        part.casefold() for part in rel.parts
    ):
        raise ValueError(f'请选择编译后的 Markdown 页面 {rel}')
    lines = path.read_text(encoding='utf-8').splitlines()
    heading = selector.get('heading')
    needle = selector.get('contains')
    if bool(heading) == bool(needle):
        raise ValueError(f'每条来源需指定唯一 heading 或 contains {selector}')
    matches = [
        i
        for i, line in enumerate(lines)
        if (line == '## ' + heading if heading else needle in line)
    ]
    if len(matches) != 1:
        raise ValueError(f'来源缺失或有歧义，请复核 {selector}')
    start = matches[0]
    end = start + 1
    if heading:
        while end < len(lines) and not lines[end].startswith(('# ', '## ')):
            end += 1
        while end > start + 1 and not lines[end - 1].strip():
            end -= 1
    excerpt = '\n'.join(lines[start:end])
    return dict(
        path=rel.as_posix(),
        section=heading or needle,
        lines=[start + 1, end],
        sha256=digest(excerpt.encode()),
    ), excerpt


KINDS = {
    'steps': 'workflow',
    'flows': 'dataflow',
    'panels': 'explainer',
    'events': 'timeline',
    'nodes': 'tree',
}


def suggest(question):
    """Give the author a starting point. Never guess evidence or mutate an existing topic."""
    rules = [
        ('explainer', r'一页|解释页|explainer|one.page'),
        ('dataflow', r'数据流|血缘|流向|去向|data[ -]?flow|lineage'),
        ('timeline', r'时间线|演进|里程碑|编年|timeline|chronology|milestones?'),
        ('tree', r'层级|归属|分类|树状|目录树|hierarch|taxonomy|\btree\b'),
        ('workflow', r'阅读|导读|先读|流程|步骤|workflow|reading order'),
        ('explainer', r'为什么|为何|如何判断|如何选择|区别|对比|\b(why|compare|explain)\b'),
    ]
    return next((kind for kind, pattern in rules if re.search(pattern, question, re.I)), 'workflow')


def topic_kind(spec):
    keys = [key for key in KINDS if key in spec]
    if set(keys) == {'nodes', 'flows'}:
        keys = ['flows']
    if len(keys) != 1 or keys == ['flows'] and 'nodes' not in spec:
        raise ValueError('请使用 steps、nodes + flows、nodes、events 或 panels 中的一种结构')
    kind = KINDS[keys[0]]
    if spec.get('kind', kind) != kind:
        raise ValueError(f'kind 与配置结构不一致，当前结构为 {kind}')
    return kind


def valid_id(key):
    return isinstance(key, str) and re.fullmatch('[a-z][a-z0-9-]*', key) and key != 'guide'


def compile_topic(root, spec):
    kind = topic_kind(spec)
    locale = spec.get('locale', 'zh-CN')
    meta = dict(title=spec['title'], locale=locale, quality_profile='standard', output='guide.html')
    refs = dict(nodes={}, edges={})
    excerpts = {}
    ir = dict(schema_version=1, diagram_type=kind, meta=meta)

    def capture(key, selectors):
        if not valid_id(key) or key in excerpts:
            raise ValueError(f'无效或重复的 ID {key}')
        if not isinstance(selectors, list) or not selectors:
            raise ValueError(f'{key} 缺少来源')
        entries = [locate(root, sel) for sel in selectors]
        refs['nodes'][key] = [r for r, _ in entries]
        excerpts[key] = entries

    def edge(key, start, end, relation, selector):
        if not valid_id(key) or key in refs['edges']:
            raise ValueError(f'无效或重复的关系 ID {key}')
        if start not in excerpts or end not in excerpts or start == end:
            raise ValueError(f'{key} 的端点无效')
        ref, _ = locate(root, selector)
        refs['edges'][key] = {'kind': relation, 'from': start, 'to': end, 'source': ref}

    if kind == 'explainer':
        capture('answer', spec['sources'])
        entries = spec['panels']
    else:
        entries = spec[{'workflow': 'steps', 'timeline': 'events'}.get(kind, 'nodes')]
    if not entries or (kind != 'explainer' and len(entries) < 2):
        raise ValueError('至少两个节点或事件，解释页至少一个面板')
    for item in entries:
        capture(item['id'], item['sources'])

    if kind == 'workflow':
        meta.update(
            visual_preset='signal-flow',
            animation='trace',
            feedback_links=False,
            legend=spec.get('legend', {'mode': 'hidden'}),
        )
        ids = list(excerpts)
        relation = 'Reading order' if locale == 'en' else '建议阅读顺序'
        ir.update(
            schema_version=2,
            lanes=[dict(id='read', label=relation)],
            mainPath=ids,
            nodes=[],
            edges=[],
            cards=[],
        )
        for i, step in enumerate(entries):
            key = ids[i]
            ir['nodes'].append(
                dict(
                    id=key,
                    label=step['label'],
                    sublabel=step['question'],
                    col=i,
                    lane='read',
                    width=314,
                    href=key + '.html',
                    type=step.get('type', 'backend'),
                )
            )
            ir['cards'].append(step['card'])
            if i:
                link = ids[i - 1] + '-to-' + key
                edge(link, ids[i - 1], key, relation, step['via'])
                ir['edges'].append(
                    {'id': link, 'from': ids[i - 1], 'to': key, 'variant': 'emphasis'}
                )
    elif kind == 'dataflow':
        if not spec['flows']:
            raise ValueError('数据流必须显式指定传递关系')
        if 'viewBox' in spec:
            size = spec['viewBox']
            if not isinstance(size, list) or len(size) != 2 or not all(
                type(n) in (int, float) and n >= 360 and n < float('inf') for n in size
            ):
                raise ValueError('viewBox 需要两个不小于 360 的数值，依次指定宽度和高度')
            meta['viewBox'] = size
        ir.update(stages=[{'label': s} for s in spec['stages']], nodes=[], flows=[])
        meta['legend'] = spec.get('legend', {'mode': 'hidden'})
        for node in entries:
            item = {
                k: node[k] for k in ('id', 'label', 'sublabel', 'stage', 'row', 'type') if k in node
            }
            if not isinstance(node['stage'], int) or not 0 <= node['stage'] < len(ir['stages']):
                raise ValueError(f'阶段编号超出范围 {node["id"]}')
            item['href'] = node['id'] + '.html'
            ir['nodes'].append(item)
        for flow in spec['flows']:
            edge(flow['id'], flow['from'], flow['to'], flow['label'], flow['source'])
            ir['flows'].append({k: v for k, v in flow.items() if k != 'source'})
    elif kind == 'tree':
        parents = {n['id']: n.get('parent') for n in entries}
        if list(parents.values()).count(None) != 1:
            raise ValueError('树必须有唯一根节点')
        ir['nodes'] = []
        for node in entries:
            key = node['id']
            if parents[key] is not None:
                edge('parent-' + key, parents[key], key, 'contains', node['via'])
            seen = set()
            while key is not None:
                if key in seen:
                    raise ValueError('层级不能循环')
                seen.add(key)
                key = parents[key]
            ir['nodes'].append(
                {k: node[k] for k in ('id', 'parent', 'label', 'sublabel') if k in node}
            )
    elif kind == 'timeline':
        from datetime import datetime

        if spec['evidence'] not in ('observed', 'illustrative'):
            raise ValueError('时间线需声明 observed 或 illustrative')
        meta['evidence'] = spec['evidence']
        if 'timezone' in spec:
            meta['timezone'] = spec['timezone']
        if 'lanes' in spec:
            ir['lanes'] = spec['lanes']
        ir['events'] = []
        for event in entries:
            if datetime.fromisoformat(event['at'].replace('Z', '+00:00')).tzinfo is None:
                raise ValueError('事件时间必须带时区')
            ir['events'].append({k: v for k, v in event.items() if k != 'sources'})
    else:
        ir = explainer(spec, refs['nodes'], locale)
    return kind, ir, refs, excerpts


def explainer(spec, sources, locale):
    """Compile the answer and panel-level references into native Archify Markdown."""
    citations = {}
    declarations = []
    known = {}
    for key, rows in sources.items():
        ids = []
        for ref in rows:
            identity = (ref['path'], *ref['lines'])
            if identity in known:
                ids.append(f'[](source:{known[identity]})')
                continue
            name = f'ref-{len(declarations) + 1}'
            known[identity] = name
            start, end = ref['lines']
            title = json.dumps(ref['section'], ensure_ascii=False)
            path = json.dumps(ref['path'], ensure_ascii=False)
            declarations.append(f'@source {name} title={title} path={path} lines={start}:{end}')
            ids.append(f'[](source:{name})')
        citations[key] = ''.join(ids)
    scope = json.dumps(spec['scope'], ensure_ascii=False)
    parts = [
        f'# {spec["title"]} {{#guide}}',
        spec['answer'] + citations['answer'],
        '\n'.join([f'@answer scope={scope}', f'@meta locale={locale}', *declarations]),
    ]
    for panel in spec['panels']:
        parts.append(f'## {panel["title"]} {{#{panel["id"]}}}')
        parts.append(panel['body'].strip())
        parts.append(citations[panel['id']])
    return '\n\n'.join(parts) + '\n'


def evidence_page(spec, refs, excerpts, kind, out):
    """Keep evidence accessible even in diagram types without node href support."""
    root = out.parent.parent.parent
    en = spec.get('locale') == 'en'

    def cite(ref, text):
        a, b = ref['lines']
        href = quote(Path(os.path.relpath(root / ref['path'], out)).as_posix())
        link = f'<a href="{href}">{escape(ref["path"])} · L{a}–{b} ↗</a>'
        return f'<p>{link}</p><pre>{escape(text)}</pre>'

    labels = {
        entry['id']: escape(entry.get('label') or entry.get('title') or entry['id'])
        for field in ('steps', 'nodes', 'events', 'panels')
        for entry in spec.get(field, [])
    }
    if kind == 'explainer':
        labels['answer'] = 'Conclusion' if en else '结论'
    rows = []
    for key, entries in excerpts.items():
        target = '' if kind == 'explainer' else '#focus=' + key
        links = f'<a href="guide.html{target}">{"View" if en else "查看视图"} ↗</a>'
        if kind in ('workflow', 'dataflow'):
            links += f' · <a href="{key}.html">{"Details" if en else "详情"}</a>'
        body = ''.join(cite(r, text) for r, text in entries)
        rows.append(f'<details><summary>{labels[key]} · {key}</summary>{links}{body}</details>')
    for rel in refs['edges'].values():
        r = rel['source']
        a, b = r['lines']
        text = '\n'.join((root / r['path']).read_text(encoding='utf-8').splitlines()[a - 1 : b])
        relation = escape(rel['kind'])
        if kind == 'tree' and not en:
            relation = '包含'
        summary = f'{labels[rel["from"]]} → {labels[rel["to"]]} · {relation}'
        rows.append(f'<details><summary>{summary}</summary>{cite(r, text)}</details>')
    title = escape(spec['title'])
    return f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{title}</title><style>body{{max-width:820px;margin:6vh auto;padding:0 5vw;color:#173644;
font:16px/1.7 system-ui;overflow-wrap:anywhere}}a{{color:#007579}}details{{padding:18px 0;
border-bottom:1px solid #ccd}}summary{{cursor:pointer}}pre{{white-space:pre-wrap;font:inherit}}</style>
<a href="guide.html">← {title}</a> · <a href="../sources.json">sources.json</a>
<h1>{'Evidence' if en else '来源与关系'}</h1>{''.join(rows)}""".encode()


def page(root, folder, step, entries, locale):
    en = locale == 'en'

    def link(ref):
        dest = Path(os.path.relpath(root / ref['path'], folder)).as_posix()
        a, b = ref['lines']
        return f'<a href="{quote(dest)}">{escape(ref["path"])} · L{a}–{b} ↗</a>'

    sections = ''.join(
        f'<section>{link(r)}<pre>{escape(txt)}</pre></section>' for r, txt in entries
    )
    via = ''
    if 'via' in step:
        r, _ = locate(root, step['via'])
        via = '<p>' + ('Reading order · ' if en else '阅读顺序依据　') + link(r) + '</p>'
    return f"""<!doctype html><html lang="{escape(locale)}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(step['label'])} · Wiki</title>
<style>body{{background:#f2f7fa;color:#163044;max-width:800px;margin:5vh auto;padding:0 5vw;font:16px/1.8 system-ui;overflow-wrap:anywhere}}
a,small{{color:#007579;text-underline-offset:5px}}h1{{line-height:1.35}}
article{{background:white;padding:22px;border-left:4px solid #11998d;font-size:18px}}
section{{margin:32px 0}}pre{{font:inherit;white-space:pre-wrap}}</style>
<nav><a href="guide.html">← {'Overview' if en else '返回主图'}</a>　<a href="_sources.html">{'Evidence' if en else '来源与关系'}</a></nav>
<h1>{escape(step.get('question', step['label']))}</h1><article><small>{'Guide' if en else '导读'} · {escape(step['label'])}</small>
<br>{escape(step.get('note') or step.get('sublabel') or entries[0][0]['section'])}</article>{via}<h2>{'Source excerpts' if en else '原文摘录'}</h2>{sections}
<a href="guide.html">{'Overview' if en else '回到导读图'} ↑</a></html>""".encode()


def run(folder, args):
    root = folder.parent.parent
    out = folder / 'preview'
    if out.is_symlink():
        raise ValueError('preview 不能是符号链接')
    spec = read(folder / 'topic.json')
    kind, ir, refs, excerpts = compile_topic(root, spec)
    manifest = folder / 'sources.json'
    if manifest.is_symlink():
        raise ValueError('sources.json 不能是符号链接')
    old = read(manifest) if manifest.exists() else {}

    def evidence(item, section):
        rows = item if section == 'nodes' else [item['source']]
        return [(r['path'], r['section'], r['sha256']) for r in rows]

    review = []
    for section in ('nodes', 'edges'):
        for key, value in refs[section].items():
            previous = old.get(section, {}).get(key)
            moved = (
                section == 'edges'
                and previous
                and 'from' in previous
                and any(previous[k] != value[k] for k in ('from', 'to', 'kind'))
            )
            if old and (
                not previous or moved or evidence(previous, section) != evidence(value, section)
            ):
                review.append(key)
    token = digest(encode([spec, refs]))
    if review and args.reviewed != token:
        print(folder.name, '待复核', *review, '--reviewed', token)
        return 2
    cli = args.archify.expanduser().resolve() if args.archify else None
    pkg = cli / 'package.json' if cli else None
    renderer = old.get('renderer', '')
    if pkg and pkg.is_file():
        renderer = 'archify@' + read(pkg)['version']
    filename = 'guide.archify.md' if kind == 'explainer' else f'guide.{kind}.json'
    payload = ir.encode() if kind == 'explainer' else encode(ir)
    graph = out / 'guide.html'
    if graph.is_symlink():
        raise ValueError('预览不能是符号链接')
    render = (
        old.get('ir_sha256') != digest(payload)
        or old.get('renderer') != renderer
        or not graph.exists()
        or old.get('html_sha256') != digest(graph.read_bytes())
    )
    files = {
        folder / filename: payload,
        out / '_sources.html': evidence_page(spec, refs, excerpts, kind, out),
    }
    if kind in ('workflow', 'dataflow'):
        for step in spec.get('steps', spec.get('nodes')):
            key = step['id']
            files[out / (key + '.html')] = page(
                root, out, step, excerpts[key], spec.get('locale', 'zh-CN')
            )
    if any(p.is_symlink() for p in files):
        raise ValueError('生成文件不能是符号链接')
    changed = {p: data for p, data in files.items() if not p.exists() or p.read_bytes() != data}
    obsolete = [
        out / (k + '.html')
        for k in old.get('nodes', {})
        if valid_id(k) and out / (k + '.html') not in files and (out / (k + '.html')).exists()
    ]
    old_kind = old.get('kind', 'workflow')
    if old_kind != kind and old_kind in KINDS.values():
        prior = folder / (
            'guide.archify.md' if old_kind == 'explainer' else f'guide.{old_kind}.json'
        )
        if (
            prior.is_file()
            and not prior.is_symlink()
            and digest(prior.read_bytes()) == old.get('ir_sha256')
        ):
            obsolete.append(prior)
    refs.update(
        kind=kind,
        renderer=renderer,
        ir_sha256=digest(payload),
        topic_sha256=digest(encode(spec)),
        html_sha256=old.get('html_sha256'),
        hash='SHA-256, UTF-8, LF, no final newline, lines 1-based inclusive',
    )
    if not render and not changed and not obsolete and refs == old:
        print(folder.name, '无变化')
        return 0
    print(
        folder.name,
        '重绘主图' if render else '复用主图',
        '更新来源映射',
        *[p.name for p in changed],
    )
    if args.check:
        return 1
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        if render:
            if not cli:
                raise ValueError('请用 ARCHIFY_HOME 或 --archify 指定可信 Archify 安装目录')
            entry = cli / 'bin/archify.mjs'
            if not entry.is_file() or not pkg.exists():
                raise ValueError('找不到 Archify，请用 --archify 指向含 bin/archify.mjs 的目录')
            candidate = stage / filename
            candidate.write_bytes(payload)
            cmd = ['node', str(entry), 'finalize', kind, str(candidate), str(stage / 'guide.html')]
            if kind != 'explainer':
                cmd.extend(['--quality', 'standard'])
            result = subprocess.run(cmd + ['--json'], capture_output=True, text=True)
            if result.returncode or json.loads(result.stdout).get('status') != 'pass':
                raise ValueError(result.stdout + result.stderr)
            changed[graph] = (stage / 'guide.html').read_bytes()
            refs['html_sha256'] = digest(changed[graph])
        _, _, current, _ = compile_topic(root, spec)
        if read(folder / 'topic.json') != spec or any(current[k] != refs[k] for k in current):
            raise ValueError('生成期间来源发生变化，请重新运行')
        changed[manifest] = encode(refs)
        for path, data in changed.items():
            temp = stage / path.name
            temp.write_bytes(data)
            temp.replace(path)
        for path in obsolete:
            path.unlink(missing_ok=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('topic', help='主题短名、完整标题或 --check 时的 all')
    parser.add_argument('--wiki', type=Path)
    parser.add_argument('--suggest', action='store_true', help='根据问题建议视图，不读取 Wiki')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--reviewed', help='复核后填写本次变更指纹')
    parser.add_argument('--archify', type=Path, default=os.getenv('ARCHIFY_HOME') or None)
    args = parser.parse_args()
    if args.suggest:
        print(suggest(args.topic))
        return 0
    if not args.wiki:
        parser.error('请指定 --wiki')
    base = args.wiki.expanduser().resolve() / 'visuals'
    if base.is_symlink() or not base.parent.is_dir():
        parser.error('Wiki 根必须存在，visuals 不能是符号链接')
    folders = [
        p.parent
        for p in sorted(base.glob('*/topic.json'))
        if not p.parent.is_symlink() and not p.is_symlink()
    ]
    if not (args.topic == 'all' and args.check):
        matches = []
        for folder in folders:
            try:
                if folder.name == args.topic:
                    matches = [folder]
                    break
                if args.topic.rstrip('？?') == read(folder / 'topic.json')['title'].rstrip('？?'):
                    matches.append(folder)
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                continue
        folders = matches
        if len(folders) != 1:
            parser.error(
                '主题缺失或重名，请按 references/visualize.md 建立 topic.json 或使用唯一短名'
            )
    status = 0
    for folder in folders:
        try:
            status = max(status, run(folder, args))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            print(folder.name, error, file=sys.stderr)
            status = 3
    return status


if __name__ == '__main__':
    sys.exit(main())
