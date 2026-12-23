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


class Permissions(unittest.TestCase):
    # spectra-scenario: mcp-tcc-responsible-process / The skill measures / one script without a question
    def test_swift_is_allowed_only_for_the_script(self):
        for path in PLUGIN.glob('skills/*/SKILL.md'):
            header, body = path.read_text().split('\n---\n', 1)
            allowed = re.findall(r'^  - Bash\((swift.*)\)$', header, re.M)
            with self.subTest(path=path.parent.name):
                command = 'swift "${CLAUDE_PLUGIN_ROOT}/scripts/responsible-process.swift"'
                self.assertEqual(allowed, [f'{command} *'] if path.parent.name == 'tcc-diagnose' else [])
                if allowed:
                    self.assertIn(f'\n{command} <pid>', body)      # what the skill runs is what the header allows


if __name__ == '__main__':
    unittest.main()
