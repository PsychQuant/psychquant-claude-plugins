"""/batch-ocr-resume runs the failed pages of a folder again (#221). pdftoppm and macdoc are fakes, and no host is
contacted.

Run: python3 tests/batch-ocr/test_resume.py
"""
import os
import re
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / 'plugins/batch-ocr'
# Writes the images of two pages, or of the first page only as long as the file "half" is there.
PDFTOPPM = '''#!/bin/bash
for n in 1 2; do
  echo png > "${@: -1}-$n.png"
  [[ -e "$FAKES/half" ]] && exit 1
done
exit 0
'''
# Writes down every page it gets, and fails for page 2 as long as the file "broken" is there.
MACDOC = '''#!/bin/bash
echo "$2" >> "$FAKES/calls"
[[ "$2" == *-2.png && -e "$FAKES/broken" ]] && exit 1
echo "text of ${2##*/}" > "$4"
'''


def command_file(name):
    return (PLUGIN / 'commands' / f'{name}.md').read_text(encoding='utf-8')


class ResumeTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.fakes = self.root / 'fakes'
        self.pdfs = self.root / 'my pdfs'
        for folder in (self.fakes, self.pdfs):
            folder.mkdir()
        for name, text in (('pdftoppm', PDFTOPPM), ('macdoc', MACDOC)):
            (self.fakes / name).write_text(text)
            (self.fakes / name).chmod(0o755)
        (self.pdfs / 'a.pdf').touch()

    def run_command(self, name, arguments, session):
        """Runs the command line that the file of the command shows, as Claude Code fills it in."""
        line = re.search(r'^```bash\n(.*?)\n```$', command_file(name), re.M | re.S)[1]
        line = line.replace('${CLAUDE_PLUGIN_ROOT}', str(PLUGIN)).replace('$ARGUMENTS', arguments)
        env = {'PATH': f'{self.fakes}:/usr/bin:/bin', 'HOME': str(self.root), 'FAKES': str(self.fakes),
               'TMPDIR': str(self.root), 'BATCH_OCR_HOST': 'ocr.invalid:1', 'BATCH_OCR_SESSION_ID': session}
        return subprocess.run(['/bin/bash', '-c', line], cwd=self.root, env=env, capture_output=True, text=True)

    # spectra-scenario: batch-ocr-resume / A person runs the failed pages again / the folder of the PDFs
    def test_only_the_failed_pages_run_again_and_the_pdf_is_merged_again(self):
        (self.fakes / 'broken').touch()
        first = self.run_command('batch-ocr', shlex.quote(str(self.pdfs)), 'one')
        self.assertEqual(first.returncode, 1, first.stderr)
        self.assertRegex(first.stdout, rf'/batch-ocr-resume.*{re.escape(str(self.pdfs))}')
        self.assertEqual((self.pdfs / 'a.md').read_text().split('\n')[0::2], ['text of page-1.png', ''])

        (self.fakes / 'broken').unlink()
        (self.fakes / 'calls').unlink()
        again = self.run_command('batch-ocr-resume', shlex.quote(str(self.pdfs)), 'two')
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual((self.fakes / 'calls').read_text(), f'{self.pdfs}/a/page-2.png\n')
        self.assertEqual((self.pdfs / 'a.md').read_text(), 'text of page-1.png\n\ntext of page-2.png\n\n')
        self.assertEqual(sorted(os.listdir(self.pdfs / '.batch-ocr')), ['one', 'two'])

    # spectra-scenario: batch-ocr-resume / A PDF is split into pages / the split ended early
    def test_a_pdf_that_was_split_in_part_is_split_again(self):
        (self.fakes / 'half').touch()
        first = self.run_command('batch-ocr', shlex.quote(str(self.pdfs)), 'one')
        self.assertEqual(first.returncode, 1, first.stderr)
        self.assertFalse((self.pdfs / 'a.md').exists())

        (self.fakes / 'half').unlink()
        again = self.run_command('batch-ocr-resume', shlex.quote(str(self.pdfs)), 'two')
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual((self.pdfs / 'a.md').read_text(), 'text of page-1.png\n\ntext of page-2.png\n\n')
        self.assertEqual(sorted(os.listdir(self.pdfs / 'a')),
                         ['page-1.png', 'page-1.png.md', 'page-2.png', 'page-2.png.md'])

    # spectra-scenario: batch-ocr-resume / A PDF is split into pages / the script was stopped while it named the pages
    def test_a_split_that_was_stopped_between_two_pages_is_done_again(self):
        (self.pdfs / 'a').mkdir()
        for name in ('page-1.png', 'split-2.png', 'split-3.png'):       # it had three pages then
            (self.pdfs / 'a' / name).touch()
        (self.fakes / 'half').touch()                                   # and the next split fails, too
        self.assertEqual(self.run_command('batch-ocr', shlex.quote(str(self.pdfs)), 'zero').returncode, 1)
        self.assertFalse((self.pdfs / 'a.md').exists())
        (self.fakes / 'half').unlink()
        result = self.run_command('batch-ocr-resume', shlex.quote(str(self.pdfs)), 'one')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.pdfs / 'a.md').read_text(), 'text of page-1.png\n\ntext of page-2.png\n\n')

    # spectra-scenario: batch-ocr-resume / A person runs the failed pages again / names of folders and PDFs
    def test_any_name_of_a_folder_and_a_pdf(self):
        folder = self.root / ("che's \"$HOME\" `x` {} 考古題" + '長' * 60)
        folder.mkdir()
        name = "student's \"exam\" 100% \\n" + '題' * 60
        (folder / f'{name}.pdf').touch()
        result = self.run_command('batch-ocr-resume', shlex.quote(str(folder)), 'one')
        self.assertEqual((result.returncode, result.stderr), (0, ''))
        self.assertEqual((folder / f'{name}.md').read_text(), 'text of page-1.png\n\ntext of page-2.png\n\n')

    # spectra-scenario: batch-ocr-resume / A person runs the failed pages again / no folder, or a session id
    def test_without_a_folder_nothing_runs(self):
        for arguments, message in (('', 'Usage: batch-ocr.sh <dir-of-pdfs>'),
                                   ('20260507-1430', "'20260507-1430' is not a directory")):
            with self.subTest(arguments=arguments):
                result = self.run_command('batch-ocr-resume', arguments, 'one')
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertFalse((self.fakes / 'calls').exists())
                self.assertEqual(sorted(os.listdir(self.root)), ['fakes', 'my pdfs'])

    # spectra-scenario: batch-ocr-resume / A person asks how a session went / arguments of the two commands
    def test_the_commands_ask_for_the_folder(self):
        for name, others in (('batch-ocr-resume', ''), ('batch-ocr-status', ' [session-id]')):
            with self.subTest(name=name):
                text = command_file(name)
                hint = re.search(r'^argument-hint: "?([^"#\n]*?)"?$', text, re.M)
                self.assertIsNotNone(hint)
                self.assertTrue(hint[1].startswith('<directory-of-pdfs>' + others), hint[1])
                shown = re.findall(rf'^/{name}(?:[ \t]+(\S+))?', text, re.M)
                self.assertTrue(shown and all(one.startswith('/') for one in shown), shown)
                self.assertIn('<directory-of-pdfs>/.batch-ocr/', text)
                self.assertIn('使用者沒有給資料夾時,先問是哪一個', text)
                self.assertNotRegex(text, r'(?<!<directory-of-pdfs>/)\.batch-ocr/<')
        for name in ('batch-ocr', 'batch-ocr-resume'):
            for part in ('把資料夾寫成完整的路徑', '用單引號包成一個參數'):
                self.assertIn(part, command_file(name))
        self.assertNotIn('session-id', command_file('batch-ocr-resume').split('\n---\n')[0])


if __name__ == '__main__':
    unittest.main()
