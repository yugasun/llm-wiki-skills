"""Exercise the published examples with a disposable renderer, or a real Archify installation."""

import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'skills/llm-wiki/scripts/visualize.py'
EXAMPLE = ROOT / 'examples/weather'


class ViewTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.wiki = self.home / 'example wiki'
        shutil.copytree(
            EXAMPLE,
            self.wiki,
            ignore=shutil.ignore_patterns(
                'guide.*.json', 'guide.archify.md', 'sources.json', 'preview'
            ),
        )
        self.views = self.wiki / 'visuals'
        self.renderer = self.home / 'renderer'
        (self.renderer / 'bin').mkdir(parents=True)
        (self.renderer / 'package.json').write_text('{"version":"test"}')
        (self.renderer / 'bin/archify.mjs').write_text("""
import fs from 'node:fs';
const [, , cmd, mode, src, dest] = process.argv;
if (cmd !== 'finalize') process.exit(1);
const input = fs.readFileSync(src,'utf8');
if (mode === 'explainer' ? !src.endsWith('.archify.md') : JSON.parse(input).diagram_type !== mode)
    process.exit(2);
fs.writeFileSync(dest, mode);
console.log('{"status":"pass"}');
""")

    def invoke(self, *args, expected=0):
        run = subprocess.run(
            [
                sys.executable,
                str(CLI),
                '--wiki',
                str(self.wiki),
                '--archify',
                str(self.renderer),
                *args,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(expected, run.returncode, run.stderr + run.stdout)
        return run.stdout.strip()

    def edit(self, name, change):
        path = self.views / name / 'topic.json'
        spec = json.loads(path.read_text())
        change(spec)
        path.write_text(json.dumps(spec))

    def test_suggestions(self):
        for topic, expected in [
            ('按什么流程阅读', 'workflow'),
            ('温度数据流向哪里？', 'dataflow'),
            ('设备层级', 'tree'),
            ('Project milestones', 'timeline'),
            ('为什么缺测不能填零？', 'explainer'),
            ('一页解释数据流', 'explainer'),
        ]:
            self.assertEqual(expected, self.invoke('--suggest', topic))

    def test_examples_and_incremental_checks(self):
        for name in ('answer', 'tree', 'history', 'flow', 'read'):
            self.invoke(name)
            self.assertTrue((self.views / name / 'preview/_sources.html').exists())
        self.invoke('all', '--check')
        md = (self.views / 'answer/guide.archify.md').read_text()
        self.assertEqual(2, md.count('@source '))
        self.assertEqual(2, md.count('[](source:ref-1)'))
        flow = json.loads((self.views / 'flow/sources.json').read_text())
        self.assertEqual('queue', flow['edges']['invalid']['to'])
        self.assertEqual('verify', flow['edges']['invalid']['from'])
        page = self.wiki / 'concepts/weather.md'
        page.write_text(page.read_text().replace('每分钟', '每小时'))
        result = self.invoke('all', '--check', expected=2)
        for name in ('flow', 'read', 'answer'):
            self.assertIn(name + ' 待复核', result)
        for name in ('tree', 'history'):
            self.assertIn(name + ' 无变化', result)

    def test_birding_dataflow(self):
        notes = ROOT / 'examples/notes'
        self.wiki = self.home / 'birding'
        shutil.copytree(
            notes,
            self.wiki,
            ignore=shutil.ignore_patterns(
                'guide.*.json', 'guide.archify.md', 'sources.json', 'preview'
            ),
        )
        self.views = self.wiki / 'visuals'
        for name, language in [('birding', 'en'), ('birding-zh', 'zh-CN')]:
            self.invoke(name)
            ir = json.loads((self.views / name / 'guide.dataflow.json').read_text())
            self.assertEqual(language, ir['meta']['locale'])
            self.assertEqual([860, 512], ir['meta']['viewBox'])
            self.assertEqual(
                {'guidebook', 'answer'}, {f['to'] for f in ir['flows'] if f['from'] == 'wiki'}
            )
            self.invoke(name, '--check')
        self.edit('birding', lambda s: s.update(viewBox=[100, 100]))
        self.invoke('birding', '--check', expected=3)

    def test_invalid_shapes(self):
        self.edit('flow', lambda s: s['flows'][0].pop('source'))
        self.invoke('flow', '--check', expected=3)
        self.edit('tree', lambda s: s['nodes'][1].update(parent='temp'))
        self.invoke('tree', '--check', expected=3)
        self.edit('history', lambda s: s['events'][0].update(at='2026-04-01'))
        self.invoke('history', '--check', expected=3)
        self.edit('answer', lambda s: s.update(kind='tree'))
        self.invoke('answer', '--check', expected=3)

    def test_changed_edge_with_same_citation(self):
        self.invoke('flow')
        self.edit('flow', lambda s: s['flows'][0].update(to='board'))
        self.assertIn('sample', self.invoke('flow', '--check', expected=2))

    @unittest.skipUnless(
        os.getenv('WIKI_TEST_ARCHIFY'), 'set WIKI_TEST_ARCHIFY to run native renders'
    )
    def test_native_render(self):
        self.renderer = Path(os.environ['WIKI_TEST_ARCHIFY']).resolve()
        for name in ('answer', 'tree', 'history', 'flow', 'read'):
            with self.subTest(view=name):
                self.invoke(name)
                self.assertGreater((self.views / name / 'preview/guide.html').stat().st_size, 1000)
                self.invoke(name, '--check')


if __name__ == '__main__':
    unittest.main()
