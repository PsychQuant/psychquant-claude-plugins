"""Behavior tests for plugins/safari-browser/hooks/ask-before-front.pl (#246)."""
import json
from pathlib import Path
import subprocess
import time
import unittest

PLUGIN = Path(__file__).resolve().parents[2] / 'plugins/safari-browser'
HOOK = PLUGIN / 'hooks/ask-before-front.pl'
FILE = ' "input[type=file]" a.pdf'


def run(text):
    result = subprocess.run([str(HOOK)], input=text, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0 and result.stderr == '', result
    return result.stdout


def ask(tool_input, tool='Bash'):
    """What the hook answers: None when it says nothing, else its reason."""
    # The directory of the event has the program and a flag in its name as well.
    output = run(json.dumps({'hook_event_name': 'PreToolUse', 'cwd': '/w/safari-browser upload --native', 'tool_name': tool, 'tool_input': tool_input}, ensure_ascii=False))
    if not output:
        return None
    answer = json.loads(output)['hookSpecificOutput']
    assert set(answer) == {'hookEventName', 'permissionDecision', 'permissionDecisionReason'}, answer
    assert (answer['hookEventName'], answer['permissionDecision']) == ('PreToolUse', 'ask'), answer
    return answer['permissionDecisionReason']


class AskBeforeFront(unittest.TestCase):
    def assertAsks(self, commands):
        for command, *named in commands:
            with self.subTest(command=command):
                reason = ask({'command': command})
                self.assertIsNotNone(reason)
                self.assertEqual([flag for flag in ('--foreground', '--native', '--allow-hid') if flag in reason], sorted(named, key=('--foreground', '--native', '--allow-hid').index))

    def assertSilent(self, commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertIsNone(ask({'command': command}))

    def test_each_flag_of_each_subcommand_asks(self):
        self.assertAsks([('safari-browser upload --native' + FILE, '--native'),
                         ('safari-browser upload' + FILE + ' --allow-hid', '--allow-hid'),
                         ('safari-browser pdf --allow-hid out.pdf', '--allow-hid'),
                         ('safari-browser open https://example.org --foreground', '--foreground'),
                         ('safari-browser open u --new-window --allow-hid --foreground', '--foreground', '--allow-hid'),
                         ('safari-browser tab 2 --foreground', '--foreground'),
                         ('safari-browser tab new --foreground', '--foreground'),
                         ('safari-browser tab switch 2 --foreground', '--foreground')])

    def test_the_program_in_every_form_that_a_shell_reads(self):
        native = 'safari-browser upload --native' + FILE
        for start, end in (('cd /tmp && ', ''), ('true;', ''), ('(', ')'), ('timeout 30 ', ''), ('SAFARI_BROWSER_DAEMON=1 ', ''), ('env A=1 ', ''),
                           ('for f in a b; do\n', '\ndone'), ('if ', '; then true; fi'), ('OUT=$(', ')'), ('OUT="$(', ')"'), ('out=`', '`'),
                           ('true | ', ' 2>&1 | tail -3'), ('! ', ''), ('cat <<EOF\ntext\nEOF\n', ''), ('# a comment with a \' in it\n', '')):
            self.assertAsks([(start + native + end, '--native')])
        self.assertAsks([('~/bin/safari-browser upload --native x y', '--native'),
                         ('"$HOME/bin/safari-browser" pdf --allow-hid o.pdf', '--allow-hid'),
                         ('.build/debug/safari-browser open u --foreground', '--foreground'),
                         ("'safari-browser' \"upload\" '--native' x y", '--native'),
                         ('safari-browser \\\n  upload \\\n--native x y', '--native'),
                         ('safari-browser >/tmp/up.log upload --native x y', '--native'),
                         ('safari-browser --pacing cauchy --pacing-min-ms=9 upload --native x y', '--native'),
                         ('F=(--url "a b" --native); safari-browser upload "${F[@]}" x y', '--native'),
                         ('F=--native\nsafari-browser upload $F x y', '--native'),
                         ('SB=~/bin/safari-browser; "$SB" upload --native x y', '--native')])

    def test_a_call_without_such_a_flag_is_not_asked_about(self):
        self.assertSilent(['safari-browser get url --url example.org', 'safari-browser upload --js' + FILE, 'safari-browser documents',
                           'safari-browser open u --foreground-tab', 'safari-browser', '',
                           # The subcommand has no such flag, so the program refuses it.
                           'safari-browser upload --foreground' + FILE, 'safari-browser pdf --native o.pdf', 'safari-browser get text --native'])

    def test_a_flag_that_is_only_a_text_is_not_asked_about(self):
        js = 'safari-browser upload --js x '
        self.assertSilent([js + "a.pdf && printf '%s' 'Retry with --native'", js + "'/tmp/meeting --native.pdf'", js + '/tmp/--native.pdf', js + '-- --native',
                           js + 'a.pdf # not --native', js + 'a.pdf; git log --format="$M --native"',
                           "safari-browser open 'https://example.org/?mode=--foreground'",
                           'git log -1 --format="$M --native" ; true', 'echo "$HOME" # safari-browser upload --native x y',
                           'git commit -m "$(cat <<\'EOF\'\nsafari-browser upload --native\n`safari-browser upload --native` is new\nEOF\n)"',
                           "git commit -m 'text\nsafari-browser upload --native'",
                           'grep -rn safari-browser upload --native', 'cd ~/Developer/safari-browser && git grep -- --native', 'cat <<EOF\nsafari-browser upload --native\nEOF'])

    def test_only_the_command_counts(self):
        self.assertIsNone(ask({'command': 'safari-browser documents', 'description': 'safari-browser upload --native'}))

    def test_the_tools_of_the_mcp_server(self):
        def tool(name, *flags, **more):
            return ask({'positionals': {}, 'options': dict.fromkeys(flags, True), **more}, 'mcp__safari-browser__safari' + name)
        self.assertIn('--native', tool('_upload', 'native'))
        self.assertIn('--allow-hid', tool('_pdf', 'allow-hid'))
        self.assertIn('--foreground', tool('.open', 'foreground'))
        self.assertIn('--foreground', tool('_tab_switch', 'foreground'))
        self.assertIn('--foreground', tool('_tab_new', 'foreground'))
        self.assertIsNone(tool('_upload', 'js'))
        self.assertIsNone(tool('_upload', 'foreground'))
        self.assertIsNone(tool('_get_text', 'native'))
        self.assertIsNone(tool('_upload', options={'native': False}, positionals={'native': True, 'selector': '"native":true'}))

    def test_input_that_cannot_be_read_says_nothing(self):
        for text in ('', 'not json', '[]', '{"tool_input":{}}', '{"tool_name":"Bash","tool_input":{"command":["a"]}}', '{"tool_name":"Bash"}'):
            with self.subTest(text=text):
                self.assertEqual(run(text), '')
        # A quote or a parenthesis that never ends must not keep the hook going.
        self.assertSilent(['safari-browser upload --js "x', 'echo $(safari-browser get url', "echo 'x", 'cat <<EOF\nx'])

    def test_a_long_command_is_quick(self):
        start = time.monotonic()
        self.assertAsks([("safari-browser js '" + 'a "b" \\ é\n' * 30000 + "'; " + 'echo "é $(date) x" \\\n' * 300 + '; safari-browser upload --native x y', '--native')])
        self.assertLess(time.monotonic() - start, 5)

    def test_the_reason_tells_a_person_and_an_agent_what_to_do(self):
        reason = ask({'command': 'safari-browser upload --native /private/name.pdf y'})
        for text in ('safari-browser upload', 'front', 'keyboard', 'without the flag'):
            self.assertIn(text, reason)
        self.assertNotIn('/private', reason)
        self.assertIn('safari-browser pdf', ask({'command': 'safari-browser pdf --allow-hid x'}))

    def test_what_is_registered(self):
        entries = json.loads((PLUGIN / 'hooks/hooks.json').read_text())['hooks']['PreToolUse']
        script = '"${CLAUDE_PLUGIN_ROOT}/hooks/ask-before-front.pl"'
        self.assertEqual([(entry['matcher'], [(hook.get('if'), hook['command']) for hook in entry['hooks']]) for entry in entries],
                         [('Bash', [('Bash(safari-browser *)', script), ('Bash(*/safari-browser *)', script)]),
                          ('mcp__.*__safari[._](upload|pdf|open|tab[._](switch|new))', [(None, script)])])
        self.assertTrue(HOOK.stat().st_mode & 0o111)


if __name__ == '__main__':
    unittest.main()
