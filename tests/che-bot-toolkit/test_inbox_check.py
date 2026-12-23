"""Behavior tests for plugins/che-bot-toolkit/hooks/inbox-check.sh (#208).

The hook runs as a real process in a throwaway project that uses the bot inbox. Nothing is sent to Telegram: the hook
only reads files. macOS only (elsewhere the hook reads file times in another way).

Run: python3 tests/che-bot-toolkit/test_inbox_check.py
"""
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[2] / 'plugins/che-bot-toolkit/hooks/inbox-check.sh'
HOUR = 3600


class LastCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project, self.tools = Path(tmp.name) / 'a project', Path(tmp.name) / 'tools'
        self.project.mkdir()
        self.tools.mkdir()
        (self.project / '.bot-inbox-config.json').write_text('{"offset_file": "my offset"}')
        self.offset = self.project / 'my offset'
        self.offset.write_text('1\n')

    def said(self, age):
        stamp = time.time() - age
        os.utime(self.offset, (stamp, stamp))
        result = subprocess.run(['/bin/bash', str(HOOK)], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60,
                                env={'PATH': f'{self.tools}:{os.environ["PATH"]}', 'HOME': str(self.project),
                                     'CLAUDE_PROJECT_DIR': str(self.project)})
        self.assertEqual((result.returncode, result.stderr), (0, ''))
        return result.stdout

    # spectra-scenario: bot-inbox-session-check / The last check was some time ago / hours since the last check
    def test_hours_since_the_last_check(self):
        for gnu in (False, True):           # GNU coreutils before the tools of the system: `stat -f` means something else
            if gnu:
                (self.tools / 'stat').write_text('#!/bin/sh\necho "  File: \\"$3\\""; exit 1\n')
                (self.tools / 'stat').chmod(0o755)
            with self.subTest(gnu=gnu):
                self.assertIn('已過 2 小時', self.said(2.5 * HOUR))
                self.assertEqual(self.said(HOUR / 2), '')


if __name__ == '__main__':
    unittest.main()
