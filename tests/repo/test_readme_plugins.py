"""README.md only presents plugins that .claude-plugin/marketplace.json still lists (#123).

A plugin that leaves this marketplace keeps a pointer in the README (a heading
with "→", the 遷移公告, the Moved plugins table). What must not stay behind is
anything that presents it as installable from here:

- a row in the `## Plugins` table
- a `### <name>` section under `## MCP Server Plugins` / `## Skill Plugins`
  whose heading carries no "→"
- an install command that points at this marketplace
"""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
README = (ROOT / 'README.md').read_text(encoding='utf-8')
LISTED = {plugin['name'] for plugin in
          json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))['plugins']}
THIS_MARKETPLACE = r'(?:PsychQuant/)?psychquant-claude-plugins'


def section(title):
    """Text of the level-2 section with this exact title."""
    match = re.search(rf'^## {re.escape(title)}\n(.*?)(?=^## |\Z)', README, re.M | re.S)
    if match is None:
        raise AssertionError(f'README.md has no "## {title}" section')
    return match.group(1)


class ReadmeMatchesMarketplace(unittest.TestCase):
    def test_marketplace_json_lists_plugins(self):
        self.assertGreater(len(LISTED), 5)

    def test_every_row_of_the_plugins_table_is_listed(self):
        names = re.findall(r'^\| \*\*([^*|]+)\*\* \|', section('Plugins'), re.M)
        self.assertGreater(len(names), 3, 'the Plugins table was not found or is nearly empty')
        self.assertEqual([name for name in names if name not in LISTED], [])

    def test_every_plugin_section_is_listed_or_marked_as_moved(self):
        headings = []
        for title in ('MCP Server Plugins', 'Skill Plugins'):
            headings += re.findall(r'^### (.+)$', section(title), re.M)
        self.assertGreater(len(headings), 3)
        live = [heading for heading in headings if '→' not in heading]
        self.assertEqual([heading for heading in live if heading.strip() not in LISTED], [])

    def test_every_install_command_for_this_marketplace_names_a_listed_plugin(self):
        commands = re.findall(rf'^.*\bplugin install ([\w.-]+)@{THIS_MARKETPLACE}\b', README, re.M)
        self.assertGreater(len(commands), 0)
        self.assertEqual([name for name in commands if name not in LISTED], [])

    def test_uninstall_lines_for_moved_plugins_are_not_mistaken_for_installs(self):
        # The migration notices tell people to uninstall the old copy; those lines
        # name plugins that are no longer listed, and that is correct.
        uninstalls = re.findall(rf'plugin uninstall ([\w.-]+)@{THIS_MARKETPLACE}', README)
        self.assertTrue(uninstalls)
        self.assertEqual([name for name in uninstalls if name in LISTED], [])


if __name__ == '__main__':
    unittest.main()
