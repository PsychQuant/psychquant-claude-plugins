"""MARKETPLACES.md, the directory of marketplaces, and the script that writes it.

These tests do not use the network: what other repositories list changes without a commit here.

Run: python3 tests/repo/test_marketplace_directory.py
"""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('directory', ROOT / 'scripts/build_marketplace_directory.py')
directory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(directory)

PAGE = directory.PAGE.read_text(encoding='utf-8')
CONTENTS = json.loads(directory.LIST.read_text(encoding='utf-8'))
AGAIN = 'run python3 scripts/build_marketplace_directory.py'


class ThePage(unittest.TestCase):
    def test_the_plugins_of_this_marketplace(self):
        listed = json.loads((ROOT / directory.MANIFEST).read_text(encoding='utf-8'))
        shown = re.findall(rf'^\| `([^@`]+)@{listed["name"]}` \|', PAGE, re.M)
        self.assertEqual(sorted(shown), sorted(plugin['name'] for plugin in listed['plugins']), AGAIN)

    def test_every_repository_of_the_list_once(self):
        repositories = [repository for group in CONTENTS['groups'].values() for repository in group]
        self.assertEqual(len(repositories), len(set(repositories)))
        shown = set(re.findall(r'\| \[([^\]]+)\]\(https://github\.com/\1\) \|$', PAGE, re.M))
        self.assertEqual(shown, set(repositories), AGAIN)

    def test_every_description_belongs_to_a_plugin(self):
        self.assertEqual([name for name in CONTENTS['descriptions'] if f'| `{name}` |' not in PAGE], [])


class TheScript(unittest.TestCase):
    def test_a_description_becomes_one_cell(self):
        for text, cell in {
            'Does this. Then that.': 'Does this',
            '做這件事。再做那件事。': '做這件事',
            'v2.2.0: Does this': 'Does this',
            'Reads a|b\n<c>': 'Reads a\\|b &lt;c>',
            'word ' * 40: ('word ' * 18).strip() + '…',
            '字' * 100: '字' * 90 + '…',
            '': '',
        }.items():
            with self.subTest(text):
                self.assertEqual(directory.short(text), cell)

    def test_the_text_of_a_page(self):
        marketplaces = {'o/r': ('m', [('a', 'one'), ('b', 'two')]), 'o/s': ('n', [('a', 'three')])}
        text = directory.page({'G': ['o/r'], 'H': ['o/s']}, marketplaces, {'b@m': 'better'})
        self.assertIn('2 個公開的 marketplace，一共列出 3 個 plugin', text)
        self.assertIn('## G\n\n| 安裝時的名稱 | 用途 | marketplace |\n|---|---|---|\n'
                      '| `a@m` | one | [o/r](https://github.com/o/r) |\n| `b@m` | better |', text)
        self.assertIn('- `a@m`、`a@n`\n', text)

    def test_this_marketplace_is_read_from_its_folder(self):
        listed = json.loads((ROOT / directory.MANIFEST).read_text(encoding='utf-8'))
        self.assertEqual(directory.read(directory.HERE, directory.MANIFEST), listed)
        self.assertIsNone(directory.read(directory.HERE, 'gone.json'))

    def test_no_plugin_is_listed_twice(self):
        self.assertNotIn('兩個以上', directory.page({'G': ['o/r']}, {'o/r': ('m', [('a', 'one')])}))


if __name__ == '__main__':
    unittest.main()
