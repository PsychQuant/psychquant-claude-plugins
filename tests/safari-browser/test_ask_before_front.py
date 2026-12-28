"""Behavior tests for plugins/safari-browser/hooks/ask-before-front.sh (#246)."""
import json
from pathlib import Path
import subprocess
import time
import unittest

PLUGIN = Path(__file__).resolve().parents[2] / 'plugins/safari-browser'
HOOK = PLUGIN / 'hooks/ask-before-front.sh'


def ask(kind, tool_input, tool='Bash', **more):
    """What the hook answers: None when it says nothing, else its decision and reason."""
    event = {'hook_event_name': 'PreToolUse', 'cwd': '/w/safari-browser --native', 'tool_name': tool, 'tool_input': tool_input, **more}
    result = subprocess.run(['/bin/bash', str(HOOK), kind], input=json.dumps(event, ensure_ascii=False), capture_output=True, text=True, timeout=30)
    assert result.returncode == 0 and result.stderr == '', result
    if not result.stdout:
        return None
    answer = json.loads(result.stdout)['hookSpecificOutput']
    assert answer['hookEventName'] == 'PreToolUse' and set(answer) == {'hookEventName', 'permissionDecision', 'permissionDecisionReason'}, answer
    return answer['permissionDecision'], answer['permissionDecisionReason']


class AskBeforeFront(unittest.TestCase):
    def assertAsks(self, flag, answer):
        self.assertIsNotNone(answer)
        self.assertEqual(answer[0], 'ask')
        self.assertIn(flag, answer[1])

    def test_each_of_the_three_flags_asks_and_is_named(self):
        for command, flag in (('safari-browser upload --native "input[type=file]" a.pdf', '--native'),
                              ('safari-browser pdf --allow-hid out.pdf', '--allow-hid'),
                              ('safari-browser open https://example.org --foreground', '--foreground'),
                              ('safari-browser upload \\\n--native x a.pdf', '--native'),
                              ('cd /tmp;\tsafari-browser pdf\t--allow-hid', '--allow-hid'),
                              ("F=('--native'); safari-browser upload \"${F[@]}\" x a.pdf", '--native')):
            with self.subTest(command=command):
                self.assertAsks(flag, ask('name', {'command': command}))

    def test_two_flags_are_both_named(self):
        reason = ask('name', {'command': 'safari-browser open u --new-window --allow-hid --foreground'})[1]
        self.assertIn('--allow-hid', reason)
        self.assertIn('--foreground', reason)
        self.assertNotIn('--native', reason)

    def test_other_commands_are_not_asked_about(self):
        for command in ('safari-browser get url --url example.org', 'safari-browser upload --js x a.pdf', 'safari-browser open u --foreground-tab',
                        'safari-browser get text x--native', 'safari-browser documents'):
            with self.subTest(command=command):
                self.assertIsNone(ask('name', {'command': command}))

    def test_a_command_that_only_mentions_a_flag_is_not_asked_about(self):
        # Claude Code runs the hook without its condition for a command that it cannot take apart.
        for command in ('git log -1 --format="$M --native" ; true', 'grep -rn -- --foreground "$D"; echo safari-browser',
                        'git commit -m "$(cat <<\'EOF\'\nThe text of `safari-browser upload --native` is shorter\nEOF\n)"',
                        'grep safari-browser upload.txt --native'):
            with self.subTest(command=command):
                self.assertIsNone(ask('name', {'command': command}))

    def test_the_program_after_what_a_shell_allows_before_it(self):
        for start in ('', 'cd /tmp && ', 'true;', '(', 'timeout 30 ', 'SAFARI_BROWSER_DAEMON=1 ', 'for f in a b; do\n', 'true |'):
            with self.subTest(start=start):
                self.assertAsks('--native', ask('name', {'command': start + 'safari-browser --pacing cauchy upload --native x a.pdf'}))

    def test_only_the_command_counts(self):
        # The directory of these events has a flag in its name as well.
        self.assertIsNone(ask('name', {'command': 'safari-browser documents', 'description': 'List tabs, without --native'}))
        self.assertAsks('--native', ask('name', {'description': 'Upload', 'command': 'safari-browser upload "a \\"b\\"" --native f'}))

    def test_the_program_by_its_path(self):
        for command in ('~/bin/safari-browser upload --native x a.pdf', '"$HOME/bin/safari-browser" pdf --allow-hid o.pdf',
                        '.build/debug/safari-browser --pacing cauchy --pacing-min-ms 9 open u --foreground', '/x/safari-browser tab 2 --foreground'):
            with self.subTest(command=command):
                self.assertIsNotNone(ask('path', {'command': command}))
        # That condition lets through every command with a variable in it, so the hook looks for the program itself.
        for command in ('cd ~/Developer/safari-browser && git commit -m "$M: --native"', 'grep -- --native "$D/safari-browser/README.md"',
                        'echo "$X" --native', 'ls $D/safari-browser opened --native', '~/bin/safari-browser get url'):
            with self.subTest(command=command):
                self.assertIsNone(ask('path', {'command': command}))

    def test_the_tools_of_the_mcp_server(self):
        tool = 'mcp__safari-browser__safari_upload'
        for key, flag in (('native', '--native'), ('allow-hid', '--allow-hid'), ('foreground', '--foreground')):
            with self.subTest(key=key):
                self.assertAsks(flag, ask('mcp', {'positionals': {'file': 'a'}, 'options': {key: True}}, tool))
                self.assertIsNone(ask('mcp', {'options': {key: False}}, tool))
        self.assertIsNone(ask('mcp', {'positionals': {'selector': '"native":true'}, 'options': {'js': True}}, tool))

    def test_input_that_cannot_be_read_says_nothing(self):
        for text in ('', 'not json', '{"tool_input":{}}'):
            result = subprocess.run(['/bin/bash', str(HOOK), 'name'], input=text, capture_output=True, text=True)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (0, '', ''))

    def test_a_long_command_is_quick(self):
        start = time.monotonic()
        self.assertAsks('--native', ask('name', {'command': "safari-browser js '" + 'a "b" \\ é\n' * 30000 + "'; safari-browser upload --native x y"}))
        self.assertLess(time.monotonic() - start, 5)

    def test_the_reason_tells_a_person_and_an_agent_what_to_do(self):
        reason = ask('name', {'command': 'safari-browser upload --native x y'})[1]
        self.assertIn('front', reason)
        self.assertIn('keyboard', reason)
        self.assertIn('without', reason)

    def test_what_is_registered(self):
        entries = json.loads((PLUGIN / 'hooks/hooks.json').read_text())['hooks']['PreToolUse']
        script = '"${CLAUDE_PLUGIN_ROOT}/hooks/ask-before-front.sh" '
        self.assertEqual([(entry['matcher'], [(hook.get('if'), hook['command']) for hook in entry['hooks']]) for entry in entries],
                         [('Bash', [('Bash(safari-browser *)', script + 'name'), ('Bash(*/safari-browser *)', script + 'path')]),
                          ('mcp__.*__safari[._](upload|pdf|open|tab[._].*)', [(None, script + 'mcp')])])
        self.assertTrue(HOOK.stat().st_mode & 0o111)


if __name__ == '__main__':
    unittest.main()
