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
# The tools that a skill or command may let Claude use without a question, by server. Before you add one, read what it
# does in the code of the server, because its name and description can leave something out: it only reads or shows
# something, or adds something new. Leave out a tool that also replaces, moves, completes, deletes or takes back what is
# there, writes or uploads a file, publishes, sends, or changes a setting.
REVIEWED = {f'mcp__plugin_{server}__{tool}' for server, tools in {
    'che-apple-notes-mcp_notes': 'list_folders list_notes list_notes_quick get_note search_notes undo_history '
                                 'create_folder create_note create_notes_batch',
    # The first call after an answer tells Telegram that the messages before `offset` were read.
    'che-telegram-mcp_telegram-bot': 'get_updates',
    'che-things-mcp_things': 'get_inbox get_today get_upcoming get_anytime get_someday get_logbook get_projects get_areas '
                             'get_tags get_selected_todos get_todos_in_project get_todos_in_area get_projects_in_area '
                             'search_todos check_auth_status show_todo show_project show_list show_quick_entry '
                             'add_todo add_project add_area add_tag add_checklist_items create_todos_batch',
    # Not here, by what the server does: `zotero_find_duplicates` can merge, `zotero_add_to_collection` replaces the list of
    # collections of the item, `zotero_build_index` and the tools that change the graph write their file anew.
    'che-zotero-mcp_zotero': 'academic_compare_papers academic_get_citations academic_get_references academic_lookup_doi '
                             'academic_search academic_search_author orcid_get_publications resolve_references '
                             'graph_citation_network graph_co_author_stats graph_community graph_neighbors graph_query '
                             'graph_shortest_path graph_stats zotero_get_annotations zotero_get_attachments '
                             'zotero_get_collections zotero_get_config zotero_get_items_in_collection zotero_get_metadata '
                             'zotero_get_my_publications zotero_get_notes zotero_get_recent zotero_get_tags '
                             'zotero_list_groups zotero_search zotero_search_by_doi zotero_semantic_search zotero_to_apa '
                             'zotero_to_biblatex_apa zotero_add_item_by_doi zotero_create_collection '
                             'zotero_create_item import_publications_to_zotero',
    # Not here, by what the server does: `db_query` and `db_describe` also run a second statement, which can drop a table or
    # write a file, `db_connect` can create a file and replaces the connection, `refresh_docs` writes its file anew (#226).
    'che-duckdb-mcp_duckdb': 'search_docs list_sections get_section list_functions get_function_docs get_sql_syntax '
                             'get_doc_info db_list_tables db_info',
}.items() for tool in tools.split()}


def without_skill_file(names):
    """The folders in `skills/` of the plugins that hold files, but no `SKILL.md`. The case of the letters counts."""
    folders = {m[0] for m in (re.match(r'plugins/[^/]+/skills/[^/]+(?=/)', name) for name in names) if m}
    return sorted(folder for folder in folders if f'{folder}/SKILL.md' not in names)


def servers(root, plugin):
    file = root / 'plugins' / plugin / '.mcp.json'
    config = json.loads(file.read_text(encoding='utf-8')) if file.is_file() else {}
    return {f'mcp__plugin_{plugin}_{server}__' for server in config.get('mcpServers', config)} | USES.get(plugin, set())


def wrong_tools(root, names, reviewed=REVIEWED):
    """The MCP tools in the front matter of a Markdown file that the plugin does not have, or that nobody reviewed.

    In a file under agents/ only the name counts: Claude Code does not read `allowed-tools` there."""
    found = []
    for name in names:
        if name.endswith('.md') and name.startswith('plugins/'):
            front = re.match(r'---\n(.*?)\n---', (root / name).read_text(encoding='utf-8'), re.S)
            for tool in re.findall(r'mcp__[\w*-]+', front[1] if front else ''):
                server = tool[:tool.rfind('__') + 2]
                if server not in servers(root, name.split('/')[1]) or '/agents/' not in name and tool not in reviewed:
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
                                ('mcp__plugin_a-mcp_a__set_it', True),
                                ('mcp__plugin_a-mcp_a__*', True), ('mcp__plugin_a-mcp_a', True)):
                with self.subTest(tool=tool):
                    (root / name).write_text(f'---\nname: x\nallowed-tools:\n  - {tool}\n---\nBody mcp__other__tool\n')
                    self.assertEqual(wrong_tools(root, [name], {'mcp__plugin_a-mcp_a__get_it'}), [(name, tool)] if wrong else [])


if __name__ == '__main__':
    unittest.main()
