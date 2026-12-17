"""Exercise the README examples against the Skill's own published source files."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class SkillDemoTest(unittest.TestCase):
    def test_both_locales_resolve_the_public_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / 'skills', root / 'skills')
            cli = root / 'skills/llm-wiki/scripts/visualize.py'
            for slug in ('llm-wiki', 'llm-wiki-zh'):
                topic = Path('visuals') / slug / 'topic.json'
                (root / topic).parent.mkdir(parents=True)
                shutil.copyfile(ROOT / topic, root / topic)
                spec = json.loads((root / topic).read_text())
                self.assertEqual(
                    {f['to'] for f in spec['flows'] if f['from'] == 'pages'},
                    {'query', 'visual', 'review'},
                )
                for entry in spec['nodes']:
                    self.assertTrue(entry['sources'])
                    for ref in entry['sources']:
                        self.assertTrue(ref['path'].startswith('skills/llm-wiki/'))
                result = subprocess.run(
                    [sys.executable, str(cli), '--wiki', tmp, slug, '--check'],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn('guide.dataflow.json', result.stdout)
                self.assertFalse((root / topic.parent / 'preview').exists())


if __name__ == '__main__':
    unittest.main()
