"""This repository is public: no tracked file names somebody's home directory (#148).

Scope follows the command the issue used to find them,

    git grep -n -E '/Users/[a-z0-9_]+/' -- ':!tests'

so tests/ is not scanned. That is a scope choice, not a claim that tests/ is
clean: tests/archive-first/test_hooks.sh still writes out a real home
directory in its hook fixtures (ten lines).

Write `~`, `$HOME`, `${HOME}`, `${CLAUDE_PLUGIN_ROOT}`, or a placeholder such
as /Users/<you>/ or /Users/you/ instead of a real account name. The pattern
also matches generic account names such as /home/runner/, /home/node/ or
/home/linuxbrew/ (none is in a tracked file today); add such a name to
PLACEHOLDER_NAMES if one is ever meant to be there.

A failure names the file and line only. It never prints the path it found, so
the test log does not repeat it.
"""
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]

# /Users/<name> (macOS) or /home/<name> (Linux), where <name> looks like an
# account name and the path may end there. Placeholders written with other
# characters (<you>, $USER, {user}) do not match and need no entry below.
# /home behind a letter, digit, `_`, `.` or `-` is a folder in a URL or a longer
# path (https://example.com/home/docs, src/home/components) and does not match.
# /Users has no such limit, so /Volumes/<disk>/Users/<name> is still found.
HOME_PATH = re.compile(rb'(?:/Users|(?<![A-Za-z0-9_.-])/home)/([A-Za-z0-9_][A-Za-z0-9_.-]*)')
PLACEHOLDER_NAMES = {b'you', b'user', b'username', b'yourname', b'name', b'example', b'Shared'}


def home_paths(data: bytes):
    """Line numbers (1-based) in data that hold a home path with a real-looking name."""
    lines = []
    for number, line in enumerate(data.split(b'\n'), 1):
        # A full stop at the end belongs to the sentence, not to the name.
        if any(m.group(1).rstrip(b'.') not in PLACEHOLDER_NAMES for m in HOME_PATH.finditer(line)):
            lines.append(number)
    return lines


class TheCheckItself(unittest.TestCase):
    def test_it_finds_a_home_path_on_either_system(self):
        self.assertEqual(home_paths(b'ok\n"command": "/Users/alice/bin/tool"\n'), [2])
        self.assertEqual(home_paths(b'cd /home/bob_2/src\n'), [1])

    def test_it_finds_a_home_path_that_ends_at_the_name(self):
        for text in (b'HOME=/Users/alice', b'cd "/Users/alice"', b'cd /home/bob_2', b'It is in /Users/alice.'):
            with self.subTest(text=text):
                self.assertEqual(home_paths(text), [1])

    def test_it_finds_a_home_path_behind_a_prefix(self):
        for text in (b'file:///Users/alice/x', b'file:///home/bob/x', b'host:/home/bob/x', b'/Volumes/Disk/Users/alice/x',
                     b'-I/Users/alice/include'):
            with self.subTest(text=text):
                self.assertEqual(home_paths(text), [1])

    def test_a_folder_named_home_in_a_url_or_a_longer_path_passes(self):
        for text in (b'https://example.com/home/docs/a', b'https://example.com/home/docs', b'src/home/components/x.ts',
                     b'./home/components/x.ts'):
            with self.subTest(text=text):
                self.assertEqual(home_paths(text), [])

    def test_placeholders_and_variables_pass(self):
        for text in (b'/Users/<you>/.claude', b'/Users/you/.claude', b'/home/user/project',
                     b'HOME=/Users/you', b'It is in /Users/you.', b'/Users/... and /Users/<you>',
                     b'${HOME}/bin/tool', b'~/bin/tool', b'$HOME/.claude', b'/Users/$USER/x',
                     b'/Users/Shared/tool', b'.../psychquant-claude-plugins/plugins'):
            with self.subTest(text=text):
                self.assertEqual(home_paths(text), [])

    def test_a_placeholder_does_not_hide_a_real_name_on_the_same_line(self):
        self.assertEqual(home_paths(b'/Users/you/a and /Users/carol/b'), [1])


@unittest.skipUnless(shutil.which('git') and (ROOT / '.git').exists(), 'needs the git checkout')
class TrackedFiles(unittest.TestCase):
    def test_no_tracked_file_outside_tests_names_a_home_directory(self):
        listed = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-z', '--', '.', ':!tests'],
                                capture_output=True, check=True).stdout
        names = [name for name in listed.decode().split('\0') if name]
        self.assertGreater(len(names), 100, 'git ls-files returned too little to trust the scan')
        found = []
        for name in names:
            path = ROOT / name
            if not path.is_file() or path.is_symlink():
                continue
            found += [f'{name}:{line}' for line in home_paths(path.read_bytes())]
        self.assertEqual(found, [], 'a home directory path is written in: ' + ', '.join(found))


if __name__ == '__main__':
    unittest.main()
