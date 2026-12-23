"""Behavior tests for plugins/che-bot-toolkit: the SessionStart hook and the two scripts (#208, #213, #215).

Everything runs as a real process in a throwaway project that uses the bot inbox. Nothing is sent to Telegram, and
`claude`, `osascript` and `launchctl` are fakes that only write down how they were called.

Run: python3 tests/che-bot-toolkit/test_inbox_check.py
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / 'plugins/che-bot-toolkit'
HOOK = PLUGIN / 'hooks/inbox-check.sh'
HOUR = 3600
# As a file name, each of these ran as a part of the program that read it.
AS_CODE = ("x'+str(__import__('os').system('touch RAN'))+'", "x').close() or __import__('os').system('touch RAN') or open('x")


class BotInboxTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.project, self.tools = self.root / f'a "project" {self.root.name}', self.root / 'tools'
        self.project.mkdir()
        self.tools.mkdir()
        self.config(offset_file='my offset')

    def config(self, **settings):
        (self.project / '.bot-inbox-config.json').write_text(json.dumps(settings))

    def tool(self, name, text):
        (self.tools / name).write_text(f'#!/bin/sh\n{text}\n')
        (self.tools / name).chmod(0o755)

    def run_script(self, script, *args, **extra):
        result = subprocess.run(['/bin/bash', str(script), *args], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60,
                                cwd=self.root, env={'PATH': f'{self.tools}:{os.environ["PATH"]}', 'HOME': str(self.root),
                                                    'CLAUDE_PROJECT_DIR': str(self.project), **extra})
        self.assertEqual((result.returncode, result.stderr), (0, ''))
        self.assertEqual([str(p) for p in self.root.rglob('RAN')], [], 'text of the project ran as code')
        return result.stdout

    def run_hook(self, **extra):
        return self.run_script(HOOK, **extra)

    def two_items(self, name):
        (self.project / name).write_text('{"items": [1, 2]}')


class LastCheck(BotInboxTestCase):
    def said(self, age):
        offset = self.project / 'my offset'
        offset.write_text('1\n')
        stamp = time.time() - age
        os.utime(offset, (stamp, stamp))
        return self.run_hook()

    # spectra-scenario: bot-inbox-session-check / The last check was some time ago / hours since the last check
    @unittest.skipUnless(sys.platform == 'darwin', 'the hook reads file times in another way there')
    def test_hours_since_the_last_check(self):
        for gnu in (False, True):           # GNU coreutils before the tools of the system: `stat -f` means something else
            if gnu:
                self.tool('stat', 'echo "  File: \\"$3\\""; exit 1')
            with self.subTest(gnu=gnu):
                self.assertIn('已過 2 小時', self.said(2.5 * HOUR))
                self.assertEqual(self.said(HOUR / 2), '')


class TextOfTheProject(BotInboxTestCase):
    """Names, settings and files of the project are data, never a part of a program (#215)."""

    # spectra-scenario: bot-inbox-session-check / The settings hold unusual text / names of the pending file
    def test_names_of_the_pending_file(self):
        for name in ("it's pending.json", 'a "b" $HOME `id`.json', *AS_CODE):
            for script, args in ((HOOK, ()), (PLUGIN / 'scripts/inbox-install.sh', (str(self.project), 'status'))):
                with self.subTest(name=name, script=script.name):
                    self.tool('launchctl', 'exit 0')
                    self.config(pending_file=name)
                    self.two_items(name)
                    self.assertIn('2 個待審核項目', self.run_script(script, *args))

    # spectra-scenario: bot-inbox-session-check / The settings hold unusual text / module in the project
    def test_module_in_the_project(self):
        (self.project / 'json.py').write_text('open("RAN", "w")')
        self.two_items('.bot-inbox-pending.json')
        self.assertIn('2 個待審核項目', self.run_hook())

    # spectra-scenario: bot-inbox-session-check / The settings hold unusual text / settings that cannot be read
    def test_settings_that_cannot_be_read(self):
        self.two_items('.bot-inbox-pending.json')
        for text in ('', '[]', 'no JSON'):
            with self.subTest(text=text):
                (self.project / '.bot-inbox-config.json').write_text(text)
                self.assertIn('2 個待審核項目', self.run_hook())


class Daemon(BotInboxTestCase):
    def setUp(self):
        super().setUp()
        self.config(telegram_group_id=-5, github_repo='o/r', bot_user_id=7, members=[{'name': "O'Neil 王"}], offset_file='my offset')
        self.answer('{"status": "no_new_messages"}')
        self.tool('osascript', f'for a in "$@"; do printf "%s\\n" "$a"; done >> "{self.root}/osascript.log"')

    def answer(self, text):
        self.tool('claude', f'printf "%s" "$2" > "{self.root}/prompt"; env > "{self.root}/env"; printf "%s" \'{text}\'')

    def run_daemon(self, *args):
        return self.run_script(PLUGIN / 'scripts/inbox-daemon.sh', str(self.project), *args)

    def asked(self):
        return (self.root / 'prompt').read_text()

    # spectra-scenario: bot-inbox-session-check / The background check runs / settings reach the background check
    def test_settings_reach_the_background_check(self):
        (self.project / 'json.py').write_text('open("RAN", "w")')
        self.run_daemon()
        for line in ('- 群組 ID: -5\n', '- GitHub repo: o/r\n', '- Bot user ID: 7\n', '"O\'Neil '):
            self.assertIn(line, self.asked())

    # spectra-scenario: bot-inbox-session-check / The background check runs / what the offset file holds
    def test_what_the_offset_file_holds(self):
        for text, asked in (('41', 42), ('0041', 42), ('a[$(touch RAN)]', 1), ('', 1), ('4 1', 1)):
            with self.subTest(text=text):
                (self.project / 'my offset').write_text(f'{text}\n')
                self.run_daemon()
                self.assertIn(f'get_updates(offset={asked},', self.asked())

    # spectra-scenario: bot-inbox-session-check / The background check runs / notification
    def test_notification(self):
        self.answer('{"status": "pending_review", "items": [1, 2]}')
        self.run_daemon()
        log = (self.root / 'osascript.log').read_text().splitlines()
        self.assertEqual(log[-2:], ['有 2 個來自 Telegram 的待審核項目', f'{self.project.name} — 開啟 Claude Code 審核'])
        self.assertNotIn('project', ''.join(log[:-2]))       # the program does not hold the name

    # spectra-scenario: bot-inbox-session-check / A session starts / the hook in the session of the background check
    def test_the_hook_in_the_session_of_the_background_check(self):
        self.two_items('.bot-inbox-pending.json')
        self.run_daemon()
        given = dict(line.split('=', 1) for line in (self.root / 'env').read_text().splitlines() if line.startswith('BOT_INBOX'))
        self.assertEqual(self.run_hook(**given), '')
        self.assertIn('2 個待審核項目', self.run_hook())


class Registered(BotInboxTestCase):
    # spectra-scenario: bot-inbox-session-check / A session starts / the registered command
    def test_the_registered_command(self):
        entry, = json.loads((PLUGIN / 'hooks/hooks.json').read_text())['hooks']['SessionStart']
        hook, = entry['hooks']
        self.assertEqual((hook['type'], entry.get('matcher', '')), ('command', ''))
        moved = self.root / 'plug ins'              # Claude Code puts the place of the plugin into the command, spaces and all
        moved.symlink_to(PLUGIN)
        self.two_items('.bot-inbox-pending.json')
        run = lambda: subprocess.run(['/bin/sh', '-c', hook['command'].replace('${CLAUDE_PLUGIN_ROOT}', str(moved))], capture_output=True,
                                     text=True, timeout=60, env={'PATH': os.environ['PATH'], 'HOME': str(self.root),
                                                                 'CLAUDE_PROJECT_DIR': str(self.project)})
        self.assertIn('2 個待審核項目', run().stdout)
        (self.project / '.bot-inbox-config.json').unlink()
        self.assertEqual((run().returncode, run().stdout, run().stderr), (0, '', ''))

    # spectra-scenario: bot-inbox-session-check / A session starts / the skill that the hook names
    def test_the_skill_that_the_hook_names(self):
        self.assertIn('請執行 inbox-pipeline skill', self.run_hook())
        self.assertIn('\nname: inbox-pipeline\n', (PLUGIN / 'skills/inbox-pipeline/SKILL.md').read_text())


if __name__ == '__main__':
    unittest.main()
