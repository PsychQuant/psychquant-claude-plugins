"""Which Bash commands the skills and commands of the plugins run, and which files they write, without asking the user
(#147, #222).

`allowed-tools` lets Claude run a command without a permission prompt. A rule that is too wide (`Bash`, `Bash(npm *)`)
lets it run any program. So every Bash rule under plugins/ must be in REVIEWED. Before you add one, check that no
argument of the command can run another program, or write a file to a place of the caller's choice. If one can, leave
the rule out: Claude Code then asks the user. The same goes for a program of the plugin.

`Write` or `Edit` without a path lets Claude write any file. So every rule for a tool that writes files must be in
REVIEWED_WRITES. Only `Edit(path)` limits the path, for all of these tools; `Write(path)` has no effect.

Run: python3 tests/repo/test_allowed_tools.py
"""
import itertools
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READS = 'only reads and prints; Claude Code checks a redirection to a file on its own'
IN_SAFARI = 'acts in Safari, as the user who asked for it; writes no file and runs no program on this Mac'
FIXED = 'one fixed command that only prints'
WRITERS = ('Write', 'Edit', 'MultiEdit', 'NotebookEdit')
NAME = r'(?!\.{1,2}[/)])[^\s~*?\[{\\/()][^*?\[{\\/()]*'
# names, then all in it. A path without a folder would be that name in every folder.
EDIT_OF_A_PATH = re.compile(rf'^Edit\((?!(?:\./)?[^/]*\))(?:~/|//|\./)?{NAME}(?:/{NAME})*(?:/(?:\*\*|\*(?:\.\w+)?))?\)$')
REVIEWED_WRITES = {}            # 'Edit(path)': why the skill needs it, and why no other file is in that path
REVIEWED = {
    **dict.fromkeys(('/usr/bin/log show *', 'cat *', 'cut *', 'echo *', 'grep *', 'head *', 'ls *', 'otool -s *', 'pgrep *',
                     'plutil -p *', 'ps *', 'sw_vers *', 'tr *', 'wc *'), READS),
    'mkdir *': 'makes empty directories; Claude Code asks for one outside the project',
    **{f'safari-browser {name} *': IN_SAFARI for name in (
        'back', 'bookmarks', 'check', 'click', 'close', 'cloud-tabs', 'console', 'cookies', 'dblclick', 'dialog dismiss',
        'dialog list', 'documents', 'downloads', 'drag', 'errors', 'fill', 'find', 'focus', 'forward', 'get',
        'highlight', 'history', 'hover', 'is', 'mouse', 'open', 'pdf-cache list', 'press', 'reload', 'scroll',
        'scrollintoview', 'select', 'set', 'snapshot', 'storage', 'tab', 'tabs', 'type', 'uncheck', 'upload', 'wait')},
    **dict.fromkeys(('safari-browser config *', 'safari-browser script list *', 'safari-browser script show *',
                     'safari-browser settings show *'),
                    'only reads the settings or the saved scripts of safari-browser, or settings of Safari, and prints them'),
    '"${CLAUDE_PLUGIN_ROOT}/bin/dropbox-ignore" preview *': 'takes one path, and only reads and prints',
    '"${CLAUDE_PLUGIN_ROOT}/scripts/responsible-process.swift" *': 'takes process numbers only, and only reads and prints',
    'defaults read com.apple.dt.Xcode IDEProvisioningTeams': FIXED,
    'security find-identity -v -p codesigning': FIXED,
    'xcrun xctrace list devices': FIXED,
    '~/bin/gfh version': FIXED,
}

# ways to write one rule into the list
FORMS = ('%s', 'Read, %s', 'Read %s', '"%s"', "'Read, %s'", '[Read, %s]', '[Read,\n"%s"]', '\n  - Read\n  - %s',
         '\n- %s', '\n  - "%s"\n  - Read', '\n\n  - %s', '\n  # Bash\n  - %s', '>\n  Read,\n  %s')


def tool_rules(text):
    """(tool, what is between its parentheses) for each rule in the front matter of one file, whatever way of writing a
    list it uses."""
    front = re.match(r'\ufeff?---[ \t]*\n(.*?)\n---[ \t]*(\n|$)', text.replace('\r\n', '\n'), re.S)
    field = re.search(r'^["\']?allowed-tools["\']?[ \t]*:((?:(?!^["\']?[\w-]+["\']?[ \t]*:).*\n?)*)',     # up to the next key
                      front[1] if front else '', re.M)
    value = re.sub(r'(^|\s)#.*', '', field[1]) if field else ''
    return re.findall(r'(?<![\w-])([\w-]+)(?:\(([^)]*)\))?', value)


def bash_rules(text):
    """The Bash rules of one file. '' is plain `Bash`."""
    return [re.sub(r':\*$', ' *', rule) for tool, rule in tool_rules(text) if tool == 'Bash']  # at the end, `:*` is ` *`


def write_rules(text):
    """The rules of one file for a tool that writes files, as they are written."""
    return [f'{tool}({path})' if path else tool for tool, path in tool_rules(text) if tool in WRITERS]


def not_reviewed(root, names):
    return [(name, rule) for name in names for rule in bash_rules((root / name).read_text(encoding='utf-8'))
            if rule not in REVIEWED]


class AllowedToolsTestCase(unittest.TestCase):
    def setUp(self):
        found = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard', 'plugins'],
                               cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\0')
        self.names = [name for name in found if name.endswith('.md') and (ROOT / name).is_file()]

    # spectra-scenario: skill-bash-preapproval / A skill or command pre-approves a Bash command / rule in this repository
    def test_every_bash_rule_is_reviewed(self):
        self.assertGreater(sum(len(bash_rules((ROOT / name).read_text(encoding='utf-8'))) for name in self.names), 20)
        self.assertEqual(not_reviewed(ROOT, self.names), [])

    # spectra-scenario: skill-bash-preapproval / A skill or command pre-approves a Bash command / rules that fail
    def test_a_rule_that_is_not_reviewed_is_found(self):
        rules = ('Bash', 'Bash(*)', 'Bash(:*)', 'Bash(npm:*)', 'Bash(sed *)', 'Bash(git *)', 'Bash(safari-browser *)',
                 'Bash(ls:*, cat:*)', 'Bash(ls*)', 'Bash(codesign -dv *)',
                 'Bash(sqlite3 -readonly -safe *)', 'Bash(${CLAUDE_PLUGIN_ROOT}/scripts/x.sh *)')
        with tempfile.TemporaryDirectory() as tmp:
            for rule, form, end in itertools.product(rules, FORMS, ('\n', '\r\n')):
                with self.subTest(rule=rule, form=form, end=end):
                    text = f'---\nname: x\nallowed-tools: {form % rule}\nmodel: haiku\n---\nBody\n'
                    (Path(tmp) / 'x.md').write_bytes(text.replace('\n', end).encode())
                    self.assertEqual(len(not_reviewed(Path(tmp), ['x.md'])), 1)

    # spectra-scenario: skill-bash-preapproval / A skill or command pre-approves a Bash command / text that is no rule
    def test_other_text_is_no_rule(self):
        for text in ('Bash', '---\ndescription: Bash\n---\nallowed-tools: Bash\n',
                     '---\nallowed-tools: Read, BashOutput\ndescription: Bash\n---\n',
                     '---\nallowed-tools:\n  - Read  # not Bash\n---\n'):
            with self.subTest(text=text):
                self.assertEqual(bash_rules(text), [])

    # spectra-scenario: skill-bash-preapproval / A skill or command pre-approves a tool that writes files / no write is pre-approved in this repository
    def test_every_rule_for_writing_files_is_reviewed(self):
        rules = [(name, rule) for name in self.names for rule in write_rules((ROOT / name).read_text(encoding='utf-8'))]
        self.assertEqual([one for one in rules if one[1] not in REVIEWED_WRITES], [])
        self.assertEqual([rule for rule in REVIEWED_WRITES if not EDIT_OF_A_PATH.search(rule)], [])

    # spectra-scenario: skill-bash-preapproval / A skill or command pre-approves a tool that writes files / forms for the list
    def test_only_edit_with_the_name_of_a_folder_or_file_can_be_reviewed(self):
        for rule in ('Edit(out/**)', 'Edit(./out/a/**)', 'Edit(~/x y/**)', 'Edit(//tmp/a.txt)', 'Edit(.x/*)', 'Edit(..x/*.md)',
                     'Edit(out/config.json)', 'Edit(~/a.txt)'):
            self.assertRegex(rule, EDIT_OF_A_PATH)
        for rule in ('Write', 'Edit', 'Edit(*)', 'Edit(**)', 'Edit(**/a)', 'Edit(./**)', 'Edit(/**)', 'Edit(~/**)', 'Edit(//**)',
                     'Edit(~)', 'Edit(.)', 'Edit(/)', 'Edit(../**)', 'Write(out/**)', 'Edit(/out/**)', 'Edit(?*)', 'Edit(.*)',
                     'Edit({*,.*})', 'Edit( **)', 'Edit([!q]*/**)', 'Edit(a/../**)', 'Edit(a/..)', 'Edit(//?*/**)', 'Edit(~*)',
                     'Edit(a/**/b)', 'Edit(a*/**)', 'Edit(~/~/**)', 'Edit(config.json)', 'Edit(./config.json)'):
            self.assertNotRegex(rule, EDIT_OF_A_PATH)

    # spectra-scenario: skill-bash-preapproval / A skill or command pre-approves a tool that writes files / write rules that fail
    def test_a_rule_for_writing_files_is_found(self):
        rules = ('Write', 'Edit', 'MultiEdit', 'NotebookEdit', 'Write(*)', 'Edit(*)', 'Write(docs/**)', 'Edit(docs/**)',
                 'Edit(//tmp/**)', 'Edit(~/x y/**)')
        for rule, form, end in itertools.product(rules, FORMS, ('\n', '\r\n')):
            with self.subTest(rule=rule, form=form, end=end):
                text = f'---\nname: x\nallowed-tools: {form % rule}\nmodel: haiku\n---\nBody\n'.replace('\n', end)
                self.assertEqual(write_rules(text), [rule])
                self.assertNotIn(rule, REVIEWED_WRITES)

    # spectra-scenario: skill-bash-preapproval / A skill or command pre-approves a tool that writes files / text that is no write rule
    def test_other_text_is_no_rule_for_writing_files(self):
        for text in ('Write', '---\ndescription: Write\n---\nallowed-tools: Edit\n',
                     '---\nallowed-tools: Read, TodoWrite, mcp__x__Edit, Bash(grep Write *)\ndescription: Edit\n---\n',
                     '---\nallowed-tools:\n  - Read  # not Write\n---\n'):
            with self.subTest(text=text):
                self.assertEqual(write_rules(text), [])

    # spectra-scenario: skill-bash-preapproval / A skill pre-approves a program of its plugin / rule and command agree
    def test_the_rule_for_a_program_of_the_plugin_is_the_command_in_the_text(self):
        seen = 0
        for name in self.names:
            text = (ROOT / name).read_text(encoding='utf-8')
            for rule in bash_rules(text):
                if '${CLAUDE_PLUGIN_ROOT}' in rule:
                    seen += 1
                    with self.subTest(name=name, rule=rule):
                        program = Path(*Path(name).parts[:2], re.search(r'\$\{CLAUDE_PLUGIN_ROOT\}/([^"\s]+)', rule)[1])
                        self.assertTrue(os.access(ROOT / program, os.X_OK), program)
                        self.assertIn('\n' + rule.removesuffix('*'), text.replace('\r\n', '\n'))
        self.assertGreater(seen, 0)


if __name__ == '__main__':
    unittest.main()
