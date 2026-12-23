"""Skills that Claude Code loads, and the MCP tools that skills and commands let it use without asking the user (#217).

Claude Code loads `skills/<name>/SKILL.md` and no other file name. It calls a tool of the MCP server of a plugin
`mcp__plugin_<plugin>_<server>__<tool>`; a rule in `allowed-tools` with any other name matches nothing.

Run: python3 tests/repo/test_skills.py
"""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# A plugin whose skills use the servers of other plugins. `telegram-bot` is in another repository.
USES = {'che-bot-toolkit': {'mcp__plugin_che-telegram-mcp_telegram-bot__'},
        'che-creative-suite': {'mcp__plugin_che-svg-mcp_svg__', 'mcp__plugin_che-pixel-mcp_pixel__'}}
# In use before this test was written: narrowing it is a change of its own.
KEPT = {'mcp__plugin_che-duckdb-mcp_duckdb__*'}
# These take data away, or change a key or the settings, and `*` holds them too: Claude Code asks the user before each.
ASKS = re.compile(r'delete|remove|empty_trash|set_auth_token|set_config|\*')


def without_skill_file(names):
    """The folders in `skills/` of the plugins that hold files, but no `SKILL.md`. The case of the letters counts."""
    folders = {m[0] for m in (re.match(r'plugins/[^/]+/skills/[^/]+(?=/)', name) for name in names) if m}
    return sorted(folder for folder in folders if f'{folder}/SKILL.md' not in names)


def servers(root, plugin):
    file = root / 'plugins' / plugin / '.mcp.json'
    config = json.loads(file.read_text(encoding='utf-8')) if file.is_file() else {}
    return {f'mcp__plugin_{plugin}_{server}__' for server in config.get('mcpServers', config)} | USES.get(plugin, set())


def wrong_tools(root, names):
    """The MCP tools in the front matter of a Markdown file that the plugin does not have, or that need a question.

    In a file under agents/ only the name counts: Claude Code does not read `allowed-tools` there."""
    found = []
    for name in names:
        if name.endswith('.md') and name.startswith('plugins/'):
            front = re.match(r'---\n(.*?)\n---', (root / name).read_text(encoding='utf-8'), re.S)
            for tool in re.findall(r'mcp__[\w*-]+', front[1] if front else ''):
                server = tool[:tool.rfind('__') + 2]
                asks = '/agents/' not in name and tool not in KEPT and ASKS.search(tool[len(server):])
                if asks or server not in servers(root, name.split('/')[1]):
                    found.append((name, tool))
    return found


class SkillsTestCase(unittest.TestCase):
    def setUp(self):
        found = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard', 'plugins'],
                               cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\0')
        self.names = [name for name in found if name and (ROOT / name).is_file()]

    # spectra-scenario: skill-files / A plugin holds a skill / skills in this repository
    def test_every_skill_folder_has_its_file(self):
        self.assertGreater(sum(name.endswith('/SKILL.md') for name in self.names), 20)
        self.assertEqual(without_skill_file(self.names), [])

    # spectra-scenario: skill-files / A plugin holds a skill / folder without the file
    def test_a_folder_without_the_file_is_found(self):
        good = ['plugins/a/skills/x/SKILL.md', 'plugins/a/skills/x/references/y.md', 'plugins/a/skills/GUIDE.md', 'plugins/a/README.md']
        self.assertEqual(without_skill_file(good), [])
        for name in ('x.md', 'skill.md', 'sub/SKILL.md'):
            with self.subTest(name=name):
                self.assertEqual(without_skill_file([*good, f'plugins/a/skills/z/{name}']), ['plugins/a/skills/z'])

    # spectra-scenario: skill-files / A skill or command names an MCP tool / tools in this repository
    def test_every_mcp_tool_is_one_of_the_plugin(self):
        self.assertEqual(wrong_tools(ROOT, self.names), [])

    # spectra-scenario: skill-files / A skill or command names an MCP tool / names that fail
    def test_a_wrong_tool_is_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, name = Path(tmp), 'plugins/a-mcp/commands/x.md'
            (root / name).parent.mkdir(parents=True)
            (root / 'plugins/a-mcp/.mcp.json').write_text('{"a": {"command": "a"}}')
            for tool, wrong in (('mcp__plugin_a-mcp_a__get_it', False), ('mcp__a-mcp__get_it', True), ('mcp__a__get_it', True),
                                ('mcp__plugin_a-mcp_b__get_it', True), ('mcp__plugin_a-mcp_a__delete_it', True),
                                ('mcp__plugin_a-mcp_a__*', True), ('mcp__plugin_a-mcp_a', True)):
                with self.subTest(tool=tool):
                    (root / name).write_text(f'---\nname: x\nallowed-tools:\n  - {tool}\n---\nBody mcp__other__tool\n')
                    self.assertEqual(wrong_tools(root, [name]), [(name, tool)] if wrong else [])


if __name__ == '__main__':
    unittest.main()
