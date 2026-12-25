"""README.md only presents plugins that .claude-plugin/marketplace.json still lists (#123).

A plugin that leaves this marketplace keeps a pointer in the README (a heading
with "→", the 遷移公告, the Moved plugins table). What must not stay behind is
anything that presents it as installable from here:

- a row in the `## Plugins` table
- a `### <name>` section under `## MCP Server Plugins` / `## Skill Plugins`
  whose heading carries no "→"
- an install command that points at this marketplace

An install command names the marketplace after the "@", not the GitHub
owner/repo that `marketplace add` takes; `<plugin>@<owner>/<repo>` fails.
"""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
README = (ROOT / 'README.md').read_text(encoding='utf-8')
MARKETPLACE = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
LISTED = {plugin['name'] for plugin in MARKETPLACE['plugins']}


def section(title):
    """Text of the level-2 section with this exact title."""
    match = re.search(rf'^## {re.escape(title)}\n(.*?)(?=^## |\Z)', README, re.M | re.S)
    if match is None:
        raise AssertionError(f'README.md has no "## {title}" section')
    return match.group(1)


def table_names(text):
    """First cell of every body row of the Markdown table in text, bold or not."""
    rows = [line for line in text.splitlines() if line.startswith('|')]
    return [row.split('|')[1].strip().strip('*') for row in rows[2:]]  # after header and |---|


def installs(text):
    """(plugin, marketplace) of every `plugin install` command, also when several share a line."""
    return re.findall(r'\bplugin install ([\w.-]+)@([\w./-]*\w)', text)


class ReadmeMatchesMarketplace(unittest.TestCase):
    def test_marketplace_json_lists_plugins(self):
        self.assertGreater(len(LISTED), 5)

    def test_every_row_of_the_plugins_table_is_listed(self):
        names = table_names(section('Plugins'))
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
        names = [name for name, marketplace in installs(README)
                 if marketplace.split('/')[-1] == MARKETPLACE['name']]
        self.assertGreater(len(names), 0)
        self.assertEqual([name for name in names if name not in LISTED], [])

    def test_every_install_command_gives_the_marketplace_name_not_owner_and_repo(self):
        self.assertEqual([f'{name}@{marketplace}' for name, marketplace in installs(README)
                          if '/' in marketplace], [])


class ReadmeParsing(unittest.TestCase):
    def test_table_row_without_bold_is_read(self):
        self.assertEqual(table_names('| Plugin | 說明 |\n|---|---|\n| **a-mcp** | x |\n| b-mcp | y |\n'),
                         ['a-mcp', 'b-mcp'])

    def test_every_install_command_on_a_line_is_found(self):
        self.assertEqual(installs('plugin install a-mcp@one && plugin install b-mcp@owner/two'),
                         [('a-mcp', 'one'), ('b-mcp', 'owner/two')])

    def test_uninstall_lines_are_not_mistaken_for_installs(self):
        # The migration notices tell people to uninstall the old copy; those lines
        # name plugins that are no longer listed, and that is correct.
        self.assertEqual(installs('claude plugin uninstall a-mcp@psychquant-claude-plugins'), [])


if __name__ == '__main__':
    unittest.main()
