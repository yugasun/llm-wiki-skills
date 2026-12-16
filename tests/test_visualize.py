"""用临时知识库和替身 CLI 测试增量行为，真实渲染另验。"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPT = Path(__file__).resolve().parents[1]/'skills/llm-wiki/scripts/visualize.py'


class VisualizeTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.topic = self.root/'visuals/demo'
        self.topic.mkdir(parents=True)
        self.source = self.root/'example.md'
        self.source.write_text('## 甲\n原文\n## 乙\n示例\n')
        (self.root/'index.md').write_text('导读顺序\n')
        self.spec = {'title': '测试', 'steps': [
            dict(id=k, label=h, question='问题', note='说明', card={},
                 sources=[dict(path='example.md', heading=h)],
                 via=dict(path='index.md', contains='导读顺序'))
            for k, h in [('one', '甲'), ('two', '乙')]]}
        self.spec['steps'][0].pop('via')
        self.save()
        (self.root/'bin').mkdir()
        (self.root/'package.json').write_text('{"version":"test"}')
        self.cli = self.root/'bin/archify.mjs'
        self.cli.write_text("""import fs from 'node:fs';
fs.writeFileSync(process.argv[5], 'html'); console.log('{"status":"pass"}')""")
        self.call(0)
        self.cli.write_text('process.exit(1)')
        self.graph = self.topic/'preview/guide.html'
        self.mapping = self.topic/'sources.json'

    def save(self):
        (self.topic/'topic.json').write_text(json.dumps(self.spec))

    def call(self, expected, *args):
        proc = subprocess.run([sys.executable, str(SCRIPT), '测试', '--wiki', str(self.root),
                               '--archify', str(self.root), *args], capture_output=True, text=True)
        self.assertEqual(proc.returncode, expected, proc.stderr + proc.stdout)
        return proc.stdout

    def test_incremental(self):
        stamp = self.graph.stat().st_mtime_ns
        self.call(0, '--check')
        self.source.write_text('\n'+self.source.read_text())
        self.call(1, '--check')
        self.call(0)
        self.assertEqual(json.loads(self.mapping.read_text())['nodes']['one'][0]['lines'], [2, 3])
        old = self.mapping.read_bytes()
        self.source.write_text('## 甲\n<script>\n## 乙\n示例\n')
        token = self.call(2).split()[-1]
        self.assertEqual(old, self.mapping.read_bytes())
        self.call(2, '--reviewed', 'stale')
        self.call(0, '--reviewed', token)
        self.assertIn('&lt;script&gt;', (self.topic/'preview/one.html').read_text())
        self.assertEqual(stamp, self.graph.stat().st_mtime_ns)
        (self.root/'index.md').write_text('导读顺序调整\n')
        self.assertIn('one-to-two', self.call(2, '--check'))

    def test_reject_unpublished_sources(self):
        for path in ('raw/notes.md', 'wiki/_archive/old.md', 'visuals/draft.md'):
            source = self.root/path
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text('## 甲\nDraft')
            self.spec['steps'][0]['sources'][0]['path'] = path
            self.save()
            self.call(3, '--check')

    def test_failure_preserves_outputs(self):
        before = {p: p.read_bytes() for p in self.topic.rglob('*') if p.is_file() and p.name != 'topic.json'}
        self.spec['steps'][0]['label'] = '改名'
        self.save()
        self.call(3)
        self.source.unlink()
        self.call(3)
        for path, data in before.items():
            self.assertEqual(path.read_bytes(), data)


if __name__ == '__main__':
    unittest.main()
