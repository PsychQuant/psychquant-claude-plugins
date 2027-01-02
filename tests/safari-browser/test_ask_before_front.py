"""Behavior tests for plugins/safari-browser/hooks/ask-before-front.pl (#246)."""
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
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
                         ('safari-browser tab switch 2 --foreground', '--foreground'),
                         ('safari-browser tab focus --url plaud --foreground', '--foreground'),
                         ('safari-browser tab focus --foreground --window-id 5 --tab-in-window 2', '--foreground'),
                         # The word can also be the value of an option.
                         ('safari-browser tab 2 --profile focus --foreground', '--foreground'),
                         ('safari-browser tab 2 --foreground --profile unmark', '--foreground')])

    # spectra-scenario: safari-browser-ask-before-front / A command with one of the flags / Bash commands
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

    # spectra-scenario: safari-browser-ask-before-front / A command with one of the flags / Bash commands
    def test_a_program_that_the_command_looks_up(self):
        call = ' upload --native x y'
        self.assertAsks([(command, '--native') for command in (
            'SB=$(command -v safari-browser); $SB' + call, 'SB="$(command -v safari-browser)"; "$SB"' + call, '"$(command -v safari-browser)"' + call,
            '$(which safari-browser)' + call, 'SB=`which safari-browser`; $SB' + call, '$(type -P safari-browser)' + call, 'SB=$(which -a safari-browser | head -1); $SB' + call,
            'if SB=$(/usr/bin/which safari-browser 2>/dev/null); then timeout 60 "$SB"' + call + '; fi', '"${SB:-$(command -v safari-browser)}"' + call)])
        self.assertSilent(['SB=$(command -v safari-browser); $SB upload --js x y  # not --native', 'GIT=$(command -v git); $GIT log -- upload --native',
                           'command -v safari-browser && git grep -e upload -- --native', 'which safari-browser; echo upload --native'])

    def test_commands_that_an_automatic_review_found_missing(self):
        native = 'safari-browser upload --native x y'
        self.assertAsks([(command, '--native') for command in (
            'F=(--native); F+=(--url plaud); safari-browser upload "${F[@]}" x y', 'F=--native; F+=" --url x"; safari-browser upload $F x y',
            'F=(--native); (F=(--js); echo "${F[@]}"); safari-browser upload "${F[@]}" x y', 'if true; then F=--native; else F=--js; fi; safari-browser upload $F x y',
            'export F=--native; safari-browser upload "$F" x y', 'declare -a F=(--native); safari-browser upload "${F[@]}" x y',
            'env -u SAFARI_BROWSER_DAEMON ' + native, 'caffeinate -i ' + native, 'timeout -k 5 30 ' + native, 'sudo -u me ' + native, 'then env A=1 ' + native,
            "bash -c '" + native + "'", 'bash -lc "cd /tmp && ' + native + '"', "eval '" + native + "'", 'nohup sh -c "' + native + '"',
            '# a comment that ends in \\\n' + native, 'echo a\\\\\n' + native,
            'cat <<EOF\n$(' + native + ')\nEOF', 'cat <<EOF\nshe said "\n`' + native + '`\nEOF', 'cat <<EOF\nx\nEOF\n' + native, "cat <<'A B'\nx\nA B\n" + native,
            'mode=--native; F=("$mode" x y); safari-browser upload "${F[@]}"', 'a=--native; b="$a"; safari-browser upload "$b" x y',
            'F=(--js x y); F[0]=--native; safari-browser upload "${F[@]}"', 'if true; then F=(--native); fi; safari-browser upload "${F[@]}" x y',
            'for F in --js --native; do safari-browser upload $F x y; done', 'set -- --native; safari-browser upload "$@" x y',
            "bash -c 'safari-browser upload \"$@\"' _ --native x y", "bash -ce '" + native + "'", "bash -c -e -- '" + native + "'",
            'SB=a; SB=~/bin/safari-browser; $SB upload --native x y', 'r=${r:-$(' + native + ')}', 'echo "${r:-`' + native + '`}"', 'F=${F:---native}; safari-browser upload $F x y',
            "bash <<'EOF'\n" + native + '\nEOF', 'ssh me bash -s <<EOF\n' + native + '\nEOF', 'cat <<EOF\n$(safari-browser upload "a&b" --native)\nEOF',
            "bash -euo pipefail -c '" + native + "'", "bash -o pipefail -c '" + native + "'", "eval -- '" + native + "'",
            'C="safari-browser upload --native"; $C x y', 'SB="safari-browser --pacing cauchy"; $SB upload --native x y', 'SB=~/bin/safari-browser; timeout 60 $SB upload --native x y',
            'nohup "safari-browser" upload --native x y', 'safari-browser "--pacing" cauchy upload --native x y', 'F=([0]=--native [1]=x); safari-browser upload "${F[@]}"',
            'out="$(case "$F" in *.pdf) ' + native + ' ;; esac)"', 'for f in *; do case $f in a) true;; *.pdf) ' + native + ';; esac; done', 'x=$(case a in a) echo ;; esac); ' + native,
            'n="$(grep case f)"; ' + native, 'n=$(echo case in); ' + native, 'x="$(if true; then case $f in a) echo;; esac; fi)"; ' + native,
            "A=1 bash <<'EOF'\n" + native + '\nEOF', 'if /bin/bash <<EOF\n' + native + '\nEOF\nthen true; fi', '/usr/bin/ssh me bash <<EOF\n' + native + '\nEOF',
            'C="timeout 60 safari-browser"; $C upload --native x y', 'SB="/Volumes/My Disk/safari-browser"; "$SB" upload --native x y',
            'find . -exec echo {} ";" -exec safari-browser upload --native x {} ";"',
            'find . -exec echo {} \\; -exec safari-browser upload --native x {} \\;',
            'find . -name a.pdf -exec safari-browser upload --native x {} \\;',
            'safari-browser > >(tee /tmp/up.log) upload --native x y', 'results=( $(' + native + ') )')])
        self.assertAsks([('safari-browser tab --profile 個人 2 --foreground', '--foreground'), ('safari-browser tab --window 2 new --foreground', '--foreground')])
        self.assertSilent(["F=--native; safari-browser upload --js x '$100 a.pdf'", 'safari-browser upload --js x "--" --native',
                           "grep -nF bash <<'E'\nsafari-browser upload --native x y\nE", "env LC_ALL=C printf '%s ' safari-browser upload --native", 'ls | xargs -I{} echo safari-browser upload --native x {}',
                           'F=(--js); safari-browser upload "${F[@]}" x "$FILE"', 'M="use --native"; git commit -m "$M"; safari-browser upload --js x "$FILE"',
                           "FILE='/tmp/meeting --native notes.m4a'; safari-browser upload --js x \"$FILE\"",
                           'F=(--js # use --native only as a fallback\n); safari-browser upload "${F[@]}" x y',
                           "cat <<'EOF'\n$(" + native + ')\nEOF', "bash -c 'echo --native' safari-browser",
                           'echo "bash -c safari-browser upload --native"'])

    def test_a_call_without_such_a_flag_is_not_asked_about(self):
        self.assertSilent(['safari-browser get url --url example.org', 'safari-browser upload --js' + FILE, 'safari-browser documents',
                           'safari-browser open u --foreground-tab', 'safari-browser', '',
                           # The subcommand has no such flag, so the program refuses it.
                           'safari-browser upload --foreground' + FILE, 'safari-browser pdf --native o.pdf', 'safari-browser get text --native',
                           'safari-browser tab is-marked --url plaud --foreground', 'safari-browser tab unmark --foreground',
                           'safari-browser tab focus --url plaud', 'safari-browser tab focus --url plaud  # without --foreground'])

    # spectra-scenario: safari-browser-ask-before-front / A command that only mentions a flag / texts with a flag in them
    def test_a_flag_that_is_only_a_text_is_not_asked_about(self):
        js = 'safari-browser upload --js x '
        self.assertSilent([js + "a.pdf && printf '%s' 'Retry with --native'", js + "'/tmp/meeting --native.pdf'", js + '/tmp/--native.pdf', js + '-- --native',
                           js + 'a.pdf # not --native', js + 'a.pdf; git log --format="$M --native"',
                           "safari-browser open 'https://example.org/?mode=--foreground'",
                           'git log -1 --format="$M --native" ; true', 'echo "$HOME" # safari-browser upload --native x y',
                           'git commit -m "$(cat <<\'EOF\'\nsafari-browser upload --native\n`safari-browser upload --native` is new\nEOF\n)"',
                           "git commit -m 'text\nsafari-browser upload --native'",
                           'grep -rn safari-browser upload --native', 'cd ~/Developer/safari-browser && git grep -- --native', 'cat <<EOF\nsafari-browser upload --native\nEOF'])

    # spectra-scenario: safari-browser-ask-before-front / A command with one of the flags / the same as bash
    def test_no_flag_that_bash_passes_is_missed(self):
        """Runs each command in bash, with a program of the same name that only writes down its arguments."""
        with tempfile.TemporaryDirectory() as folder:
            program, log = Path(folder, 'bin/safari-browser'), Path(folder, 'log')
            program.parent.mkdir()
            program.write_text('#!/bin/bash\nprintf "%s\\n" "$@" >> "$LOG"\n')
            program.chmod(0o755)
            starts = ('', 'F=--native; ', 'A=(--js); A+=("--native"); ', "F='a --native b'; ", '# c \\\n')
            around = ('%s', '(%s\n)', 'for i in 1; do %s\ndone', 'X="$(%s\n)"', "cat <<'E2'\n%s\nE2", 'nice %s')
            calls = ('safari-browser upload --native x', 'safari-browser upload --js x "a --native b"', 'safari-browser upload \\\n --native x',
                     'safari-browser upload "$F" x', 'safari-browser upload $F x', 'safari-browser upload "${A[@]}" x', 'safari-browser >o upload --native x',
                     'safari-browser upload --js x # --native', 'echo "safari-browser upload --native"')
            for start, form, call in itertools.product(starts, around, calls):
                command = start + form % call
                log.write_text('')
                subprocess.run(['/bin/bash', '-c', command], cwd=folder, capture_output=True, stdin=subprocess.DEVNULL, timeout=30,
                               env={'PATH': f'{program.parent}{os.pathsep}/usr/bin:/bin', 'LOG': str(log), 'HOME': folder})
                with self.subTest(command=command):
                    given, asked = '--native' in log.read_text().splitlines(), ask({'command': command}) is not None
                    # With a variable there can be a question too many: which one has the flag is not followed.
                    self.assertTrue(asked or not given)
                    if '$' not in call:
                        self.assertEqual(asked, given)

    def test_only_the_command_counts(self):
        self.assertIsNone(ask({'command': 'safari-browser documents', 'description': 'safari-browser upload --native'}))

    # spectra-scenario: safari-browser-ask-before-front / A command with one of the flags / MCP calls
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
        self.assertIn('safari-browser tab --foreground', tool('_tab_focus', 'foreground'))
        self.assertIsNone(tool('_tab_focus', foreground=True))
        self.assertIsNone(tool('_tab_focus', options={'foreground': False}))
        self.assertIsNone(tool('_tab_is-marked', 'foreground'))
        self.assertIsNone(tool('_upload_new', 'native'))
        self.assertIsNone(tool('_upload', options={'native': False}, positionals={'native': True, 'selector': '"native":true'}))

    # The tools of `safari-browser mcp` with one of the flags, and others with a similar name: from Tests/Fixtures/mcp-tool-names.txt
    # of PsychQuant/safari-browser. The one behind `tab <N>` and `tab new` is hidden there, so `safari.tab.focus` is the only `tab` tool with a flag.
    WITH_A_FLAG = {'safari.upload': 'native', 'safari.pdf': 'allow-hid', 'safari.open': 'foreground', 'safari.tab.focus': 'foreground'}
    WITHOUT_ONE = ('safari.tab.is-marked', 'safari.tab.unmark', 'safari.tabs', 'safari.cloud-tabs', 'safari.pdf-cache.get', 'safari.save-pdf', 'safari.focus')

    # spectra-scenario: safari-browser-ask-before-front / A command with one of the flags / the tools that the server has
    def test_the_hook_is_called_for_each_tool_of_the_server_that_has_a_flag(self):
        matcher = json.loads((PLUGIN / 'hooks/hooks.json').read_text())['hooks']['PreToolUse'][1]['matcher']
        for name in (*self.WITH_A_FLAG, *self.WITHOUT_ONE):
            for name_of_the_tool in (name, name.replace('.', '_')):
                with self.subTest(tool=name_of_the_tool):
                    tool, flag = 'mcp__safari-browser__' + name_of_the_tool, self.WITH_A_FLAG.get(name)
                    self.assertEqual(bool(re.fullmatch(matcher, tool)), flag is not None)
                    answers = {one: ask({'options': {one: True}}, tool) is not None for one in ('native', 'allow-hid', 'foreground')}
                    self.assertTrue(answers[flag] if flag else not any(answers.values()), answers)

    def test_input_that_cannot_be_read_says_nothing(self):
        for text in ('', 'not json', '[]', '{"tool_input":{}}', '{"tool_name":"Bash","tool_input":{"command":["a"]}}', '{"tool_name":"Bash"}'):
            with self.subTest(text=text):
                self.assertEqual(run(text), '')
        # An error of the hook must not stop the person's work, and exit code 2 would. A JSON of the wrong shape:
        self.assertEqual(run('{"tool_name":"Bash","tool_input":{"command":"--native"}'), '')
        # A quote or a parenthesis that never ends must not keep the hook going.
        for command in ('safari-browser get text "--native', 'echo $(printf --native', "echo '--native", 'cat <<EOF\n--native', 'F=(--native', 'echo `--native', 'echo ${--native',
                        'cat <<\'', 'eval', 'bash -c', 'env', 'a) --native ;; esac )', "echo $'--native"):
            with self.subTest(command=command):
                self.assertIsNone(ask({'command': command + ' # --native' if '--native' not in command else command}))

    def test_a_long_command_is_quick(self):
        start = time.monotonic()
        self.assertAsks([("safari-browser js '" + 'a "b" \\ é\n' * 30000 + "'; " + 'echo "é $(date) x" \\\n' * 300 + '; safari-browser upload --native x y', '--native')])
        self.assertLess(time.monotonic() - start, 5)
        # Many words and commands: hooks.json ends the hook after 10 seconds, and the question could be lost.
        start = time.monotonic()
        self.assertAsks([('echo "$(date)" a b c; ls -la\n' * 1500 + 'safari-browser upload --native x y', '--native')])
        self.assertLess(time.monotonic() - start, 5)

    def test_the_reason_tells_a_person_and_an_agent_what_to_do(self):
        reason = ask({'command': 'safari-browser upload --native /private/name.pdf y'})
        for text in ('safari-browser upload', 'front', 'do not type or copy', 'without the flag'):
            self.assertIn(text, reason)
        # From version 3.0.0 on neither command presses a key, and the clipboard holds the file of an upload.
        self.assertNotIn('uses the keyboard', reason + ask({'command': 'safari-browser pdf --allow-hid x'}))
        self.assertNotIn('/private', reason)
        self.assertIn('safari-browser pdf', ask({'command': 'safari-browser pdf --allow-hid x'}))

    def test_what_is_registered(self):
        # No `if`: with a condition Claude Code does not call the hook for `timeout 60 safari-browser ...`.
        entries = json.loads((PLUGIN / 'hooks/hooks.json').read_text())['hooks']['PreToolUse']
        script = '"${CLAUDE_PLUGIN_ROOT}/hooks/ask-before-front.pl"'
        self.assertEqual([(entry['matcher'], [(hook.get('if'), hook['command']) for hook in entry['hooks']]) for entry in entries],
                         [('Bash', [(None, script)]),
                          ('mcp__.*__safari[._](upload|pdf|open|tab[._](switch|new|focus))', [(None, script)])])
        self.assertTrue(HOOK.stat().st_mode & 0o111)


if __name__ == '__main__':
    unittest.main()
