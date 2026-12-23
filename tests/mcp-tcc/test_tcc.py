"""Tests for plugins/mcp-tcc: the script that measures the responsible process, and the references to the evidence table.

The script only reads. The tests ask about their own processes and about a pid that does not exist, and compare the
answers with the ones that the system gives to this process directly. macOS with the command line tools only.
"""
import ctypes
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / 'plugins/mcp-tcc'
SCRIPT = PLUGIN / 'scripts/responsible-process.swift'
NO_SUCH_PID = 999999      # above the largest pid of macOS


def ask_the_system(pid):
    return ctypes.CDLL(None).responsibility_get_pid_responsible_for_pid(pid)


def path_of(pid):
    buffer = ctypes.create_string_buffer(4096)
    ctypes.CDLL(None).proc_pidpath(pid, buffer, len(buffer))
    return buffer.value.decode()


@unittest.skipUnless(shutil.which('swift'), 'needs the command line tools')
class ResponsibleProcess(unittest.TestCase):
    def run_script(self, *args, script=SCRIPT):
        return subprocess.run(['swift', str(script), *map(str, args)], capture_output=True, text=True, timeout=100)

    # spectra-scenario: mcp-tcc-responsible-process / The script names the responsible process / a process with another one
    def test_another_process_is_responsible(self):
        me = os.getpid()
        responsible = ask_the_system(me)
        if responsible == me:
            self.skipTest('not tested: this process is responsible for itself here')
        result = self.run_script(me)
        self.assertEqual(result.stdout, f'{me} {path_of(me)}: responsible process {responsible} {path_of(responsible)}\n')
        self.assertEqual((result.returncode, result.stderr), (0, ''))

    # spectra-scenario: mcp-tcc-responsible-process / The script names the responsible process / a process that is its own
    def test_a_process_that_is_its_own(self):
        own = ask_the_system(os.getpid())       # the responsible process of something is responsible for itself
        result = self.run_script(own)
        self.assertEqual(result.stdout, f'{own} {path_of(own)}: responsible for itself\n')
        self.assertEqual(result.returncode, 0)

    # spectra-scenario: mcp-tcc-responsible-process / The script names the responsible process / a line break in the path
    @unittest.skipUnless(shutil.which('cc'), 'needs a compiler')
    def test_a_line_break_in_the_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            program = Path(tmp).resolve() / 'a\n1 b: responsible for itself\x1b[2J'
            subprocess.run(['cc', '-x', 'c', '-', '-o', str(program)], input='#include <stdio.h>\nint main(){return getchar();}',
                           text=True, check=True, capture_output=True, timeout=60)
            with subprocess.Popen([program], stdin=subprocess.PIPE) as process:     # ends when its stdin closes
                result = self.run_script(process.pid)
        self.assertEqual(len(result.stdout.splitlines()), 1, result.stdout)
        self.assertIn(r'/a\n1 b: responsible for itself\u{1B}[2J: responsible ', result.stdout)
        self.assertEqual(result.returncode, 0)

    # spectra-scenario: mcp-tcc-responsible-process / The script cannot tell / no such process
    def test_no_such_process(self):
        result = self.run_script(NO_SUCH_PID, os.getpid())
        lines = result.stdout.splitlines()
        self.assertTrue(lines[0].startswith(f'{NO_SUCH_PID}: no answer'), lines)
        self.assertTrue(lines[1].startswith(f'{os.getpid()} /'), lines)     # the others are still answered
        self.assertEqual(result.returncode, 1)

    # spectra-scenario: mcp-tcc-responsible-process / The script cannot tell / a macOS without the function
    def test_macos_without_the_function(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / 'copy.swift'
            text = SCRIPT.read_text()
            self.assertIn('dlsym(everywhere, "responsibility_get_pid_responsible_for_pid")', text)
            copy.write_text(text.replace('(everywhere, "responsibility_get_pid', '(everywhere, "no_such_function'))
            result = self.run_script(os.getpid(), script=copy)
        self.assertTrue(result.stderr.startswith('cannot measure: '), result.stderr)
        self.assertEqual((result.returncode, result.stdout), (69, ''))

    # spectra-scenario: mcp-tcc-responsible-process / The script cannot tell / wrong arguments
    def test_wrong_arguments(self):
        for args in ((), ('12x',), (os.getpid(), '0'), ('-5',)):
            with self.subTest(args=args):
                result = self.run_script(*args)
                self.assertTrue(result.stderr.startswith('usage: '), result.stderr)
                self.assertEqual((result.returncode, result.stdout), (64, ''))


class Evidence(unittest.TestCase):
    def setUp(self):
        table = (PLUGIN / 'references/evidence.md').read_text()
        self.rows = re.findall(r'^\| (E\d+) \| (.*) \|$', table, re.M)

    # spectra-scenario: mcp-tcc-responsible-process / A claim is looked up / references of the skills
    def test_every_reference_is_in_the_table(self):
        known = {number for number, _ in self.rows}
        for path in [*PLUGIN.glob('skills/*/SKILL.md'), PLUGIN / 'README.md', PLUGIN / 'CLAUDE.md']:
            cited = set(re.findall(r'\bE\d+\b', path.read_text()))
            with self.subTest(path=path.name):
                self.assertTrue(cited)
                self.assertEqual(cited - known, set())

    # spectra-scenario: mcp-tcc-responsible-process / A claim is looked up / one row for each number
    def test_numbers_and_statuses(self):
        numbers = [number for number, _ in self.rows]
        self.assertEqual(numbers, [f'E{n}' for n in range(1, len(numbers) + 1)])
        for number, row in self.rows:
            cells = re.split(r'(?<!\\) \| ', row)
            with self.subTest(number=number):
                self.assertEqual(len(cells), 3)
                self.assertIn(cells[1], ('已驗證', '他人實測', '類推', '未驗證'))

    # spectra-scenario: mcp-tcc-responsible-process / A claim is looked up / what nobody has seen
    def test_what_nobody_has_seen(self):
        self.assertEqual([row.split(' | ')[1] for number, row in self.rows if number == 'E52'], ['類推'])
        for skill in ('tcc-diagnose', 'tcc-instrument'):
            with self.subTest(skill=skill):
                text = (PLUGIN / 'skills' / skill / 'SKILL.md').read_text()
                self.assertRegex(text, r'Full Disk Access.*沒有人看過.*\[E52\]')


class Advice(unittest.TestCase):
    """Each piece of advice is one line of a skill. A test finds the line and reads its conditions there."""

    def line(self, skill, *parts):
        text = (PLUGIN / 'skills' / skill / 'SKILL.md').read_text()
        lines = [line for line in text.splitlines() if all(part in line for part in parts)]
        self.assertEqual(len(lines), 1, f'{skill}: {len(lines)} lines with {parts}')
        return lines[0]

    # spectra-scenario: mcp-tcc-responsible-process / Somebody follows the advice / each piece has its row
    def test_each_piece_has_its_row(self):
        for skill, *parts in (
            ('tcc-instrument', '寫死的說法', '是錯的 [E45]'),
            ('tcc-diagnose', '對話框只在**前景、互動**的環境彈出', '唯一看過的例外', '已經是自己的負責程序', 'EventKit', '[E54]'),
            ('tcc-diagnose', '沒有 `.app` 外殼的執行檔', '手動加不進去 [E55]'),
            ('tcc-diagnose', '量到的是終端機、編輯器這類 host 時', '其他程式也會有同樣的權限 [E48]'),
        ):
            with self.subTest(parts=parts):
                self.line(skill, *parts)

    # spectra-scenario: mcp-tcc-responsible-process / Somebody follows the advice / a request through setup
    def test_a_request_through_setup(self):
        line = self.line('tcc-diagnose', '手動加不進去 [E55]')
        self.assertRegex(line, r'只有兩個條件都成立，才請使用者.*`--setup`：量到的就是 server 自己，而且.*會先 self-disclaim')
        self.assertRegex(line, r'可不可行沒有紀錄 \[E55\]。少一個條件就不要跑.*不 self-disclaim 時授權會算在終端機上')

    # spectra-scenario: mcp-tcc-responsible-process / Somebody follows the advice / a project without the steps for a key
    def test_a_project_without_the_steps_for_a_key(self):
        self.assertRegex(self.line('tcc-instrument', '**最低要求**'), r'用到 EventKit 或 Apple Events 的專案，另外要有 Step 2.*Step 3')
        self.assertIn('只看 `codesign` 的 `runtime` 與 `TeamIdentifier`', self.line('tcc-instrument', '1. `otool`'))
        text = (PLUGIN / 'skills/tcc-instrument/SKILL.md').read_text()
        self.assertIn('Step 5 看它的「只需要 Accessibility 或 Full Disk Access 的專案」', self.line('tcc-instrument', '| `AXIsProcessTrusted`'))
        signing = text.split('\n## Step 5', 1)[1].split('\n### 只需要 Accessibility 或 Full Disk Access 的專案\n', 1)[1].split('\n### ', 1)[0]
        for part in ('需不需要 entitlement，沒有資料', '不帶 `--entitlements`', '不帶 `ENTITLEMENTS`', '略過 `otool`', '通過的條件只有 (a)'):
            with self.subTest(part=part):
                self.assertIn(part, signing)

    # spectra-scenario: mcp-tcc-responsible-process / A server switches to its own permission / what the skill asks for
    def test_what_a_server_that_switches_needs(self):
        text = (PLUGIN / 'skills/tcc-instrument/SKILL.md').read_text()
        part = text.split('\n### self-disclaim', 1)[1].split('\n## ', 1)[0]
        for pattern in (
            r'只在 host 沒有可用的授權時才換.*\[E51\]',
            r'`--setup` 是例外：不看 host 的授權.*只有使用者關閉時不換.*\[E51\]',
            r'必須經過 Step 5 的簽章\*\*（Developer ID 加 hardened runtime）',
            r'\n1\. .*`dlsym`.*照原本的方式執行',
            r'\n2\. .*標記「已經換過」',
            r'\n3\. 已經是自己負責時不換.*`--version`.*不換',
            r'\n4\. 給使用者關閉的方法',
            r'\n5\. .*在 stderr 印一行原因',
            r'要告訴使用者的代價.*任何以同一個使用者執行的程式',
        ):
            with self.subTest(pattern=pattern):
                self.assertRegex(part, pattern)


class Permissions(unittest.TestCase):
    # spectra-scenario: mcp-tcc-responsible-process / The skill measures / one script without a question
    def test_swift_is_allowed_only_for_the_script(self):
        for path in PLUGIN.glob('skills/*/SKILL.md'):
            header, body = path.read_text().split('\n---\n', 1)
            allowed = re.findall(r'^  - Bash\((swift.*)\)$', header, re.M)
            tools = re.findall(r'^  - (.*)$', header, re.M)
            with self.subTest(path=path.parent.name):
                # every command is named: `Bash` or `Bash(*)` would allow all of them, `swift` included
                self.assertEqual([x for x in tools if not re.fullmatch(r'Read|Grep|Bash\([\w./].* ?\S*\)', x)], [])
                command = 'swift "${CLAUDE_PLUGIN_ROOT}/scripts/responsible-process.swift"'
                self.assertEqual(allowed, [f'{command} *'] if path.parent.name == 'tcc-diagnose' else [])
                if allowed:
                    self.assertIn(f'\n{command} <pid>', body)      # what the skill runs is what the header allows


if __name__ == '__main__':
    unittest.main()
