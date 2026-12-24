"""batch-ocr reads every PDF of a folder with bestOCR (#228), and leaves every other file alone (#231, #232, #236, #240).
bestocr is a fake, and nothing is sent anywhere.

Run: python3 tests/batch-ocr/test_batch_ocr.py
"""
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / 'plugins/batch-ocr'
KEYS = ('ANTHROPIC_API_KEY', 'OPENAI_API_KEY', 'GEMINI_API_KEY')
# Writes down what it gets. The file "fail" says how often a PDF fails, "engine" which engine answers, "text" the text.
BESTOCR = r'''#!/bin/bash
[[ -e "$FAKES/no-start" ]] && exit 126
[[ "$1" == run ]] || exit 64
shift
[[ "$1" == --help ]] && exit 0
printf '%s\n' "$*" >> "$FAKES/calls"
env > "$FAKES/env"
input="$1"; name="${input##*/}"; name="${name%.pdf}"; shift
while (( $# > 0 )); do
  [[ "$1" == --out ]] && out="$2"
  shift
done
mkdir -p "$out"
left="$(cat "$FAKES/fail" 2>/dev/null)"
if (( ${left:-0} > 0 )) && [[ "$name" == a ]]; then
  echo $(( left - 1 )) > "$FAKES/fail"
  echo 'half of a page' > "$out/$name.md"
  echo 'Error: [auto] every candidate failed — vision: page 2' >&2
  echo 'Usage: bestocr <subcommand>' >&2
  exit 64
fi
if [[ -e "$FAKES/text" ]]; then cat "$FAKES/text"; else echo "text of $name"; fi > "$out/$name.md"
printf '{\n  "condition" : {\n  },\n  "engineID" : "%s",\n  "pages" : []\n}' \
  "$(cat "$FAKES/engine" 2>/dev/null || echo vision)" > "$out/$name.meta.json"
[[ -e "$FAKES/meanwhile" ]] && cp "$FAKES/meanwhile" "${input%.pdf}.md"
[[ -e "$FAKES/link" ]] && ln -s "$(cat "$FAKES/link")" "${input%.pdf}.md"
[[ -e "$FAKES/repeats" ]] && echo '  ⚠ repetition guard tripped on at least one page — inspect the output'
exit 0
'''


def command_file(name):
    return (PLUGIN / 'commands' / f'{name}.md').read_text(encoding='utf-8')


def files(folder):
    """What is in a folder, without what the runs of batch-ocr wrote for themselves."""
    return {str(path.relative_to(folder)): path.read_bytes() for path in folder.rglob('*')
            if path.is_file() and '.batch-ocr' not in path.relative_to(folder).parts}


class BatchOcrTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.fakes = self.root / 'fakes'
        self.pdfs = self.root / 'my pdfs'
        for folder in (self.fakes, self.pdfs):
            folder.mkdir()
        self.bestocr = self.fakes / 'bestocr'
        self.bestocr.write_text(BESTOCR)
        self.bestocr.chmod(0o755)
        for name in ('ssh', 'curl', 'lsof'):                # version 0.1.0 opened a tunnel, and ended what had its port
            (self.fakes / name).write_text('#!/bin/bash\ntouch "$FAKES/connected"\nexit 1\n')
            (self.fakes / name).chmod(0o755)
        self.addCleanup(lambda: self.assertFalse((self.fakes / 'connected').exists()))
        self.sessions = iter(('one', 'two', *(f'session-{number}' for number in range(3, 99))))
        for name in ('a', 'b'):
            (self.pdfs / f'{name}.pdf').write_text('pdf')

    def run_command(self, name, arguments, **env):
        """Runs the command line that the file of the command shows, as Claude Code fills it in."""
        line = re.search(r'^```bash\n(.*?)\n```$', command_file(name), re.M | re.S)[1]
        line = line.replace('${CLAUDE_PLUGIN_ROOT}', str(PLUGIN)).replace('$ARGUMENTS', arguments)
        env = {'PATH': f'{self.fakes}:/usr/bin:/bin', 'HOME': str(self.root), 'FAKES': str(self.fakes),
               'TMPDIR': str(self.root), 'BATCH_OCR_SESSION_ID': next(self.sessions), **env}
        return subprocess.run(['/bin/bash', '-c', line], cwd=self.root, env=env, capture_output=True, text=True)

    def ocr(self, options='', **env):
        return self.run_command('batch-ocr', f'{shlex.quote(str(self.pdfs))} {options}', **env)

    def calls(self):
        """The PDFs that bestocr got, in order."""
        path = self.fakes / 'calls'
        return re.findall(r'([^/\n]*)\.pdf --', path.read_text()) if path.exists() else []

    # spectra-scenario: batch-ocr-resume / A person reads a folder of PDFs / each PDF once
    def test_each_pdf_gets_its_text_and_is_read_once(self):
        result = self.ocr()
        self.assertEqual((result.returncode, result.stderr), (0, ''), result.stdout)
        self.assertEqual((self.pdfs / 'a.md').read_text(), 'text of a\n')
        self.assertEqual((self.pdfs / 'b.md').read_text(), 'text of b\n')
        self.assertRegex(result.stdout, r'OK: a\.pdf \(vision\)')
        self.assertEqual(sorted(files(self.pdfs)), ['a.md', 'a.pdf', 'b.md', 'b.pdf'])
        self.assertTrue((self.pdfs / '.batch-ocr/one/text/a/a.meta.json').is_file())

        (self.pdfs / 'c.pdf').write_text('pdf')
        self.assertEqual(self.ocr().returncode, 0)
        self.assertEqual(self.calls(), ['a', 'b', 'c'])

    # spectra-scenario: batch-ocr-resume / A person reads a folder of PDFs / options for bestocr
    def test_options_reach_bestocr(self):
        result = self.ocr('--engine vlm.glm-ocr --dpi 200 --lang zh-Hant,en --doc-type exam --priority quality --math '
                          '--document-class tabular')
        self.assertEqual(result.returncode, 0, result.stderr)
        call = (self.fakes / 'calls').read_text().splitlines()[0]
        for option in ('--engine vlm.glm-ocr', '--dpi 200', '--lang zh-Hant,en', '--doc-type exam', '--priority quality',
                       '--math', '--document-class tabular'):
            self.assertIn(option, call)
        (self.fakes / 'calls').unlink()
        (self.pdfs / 'a.md').unlink()
        self.assertEqual(self.ocr(BATCH_OCR_ENGINE='tesseract', BATCH_OCR_DPI='72').returncode, 0)
        self.assertRegex((self.fakes / 'calls').read_text(), '(?=.*--engine tesseract)(?=.*--dpi 72)')

    # spectra-scenario: batch-ocr-resume / A person reads a folder of PDFs / options that are gone
    def test_options_that_are_gone_stop_the_script(self):
        for option, why in (('--parallel 4', 'one PDF at a time'), ('--host other-mac:1', 'localhost:11434'),
                            ('--remote-host other-mac', 'localhost:11434'), ('--model glm-ocr', '--engine')):
            with self.subTest(option=option):
                result = self.ocr(option)
                self.assertEqual(result.returncode, 2)
                self.assertIn(option.split()[0], result.stderr)
                self.assertIn(why, result.stderr)
        for option in ('--dpi', '--engine', '--session', '--unknown'):
            with self.subTest(option=option):
                self.assertEqual(self.ocr(option).returncode, 2)
        self.assertEqual(self.calls(), [])
        self.assertEqual(sorted(os.listdir(self.pdfs)), ['a.pdf', 'b.pdf'])
        result = self.ocr(BATCH_OCR_HOST='other-mac:1', BATCH_OCR_PARALLEL='4')
        self.assertEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r'NOTE: BATCH_OCR_PARALLEL .*\n.*NOTE: BATCH_OCR_HOST ')

    # spectra-scenario: batch-ocr-resume / A person reads a folder of PDFs / sessions that cannot be used
    def test_a_session_that_cannot_be_used_stops_the_script(self):
        old = self.pdfs / '.batch-ocr/old/text/a/a.md'
        old.parent.mkdir(parents=True)
        old.write_text('kept')
        (self.root / 'elsewhere').mkdir()
        (self.pdfs / '.batch-ocr/linked').symlink_to(self.root / 'elsewhere')
        for how in ('option', 'variable'):
            for name in ('../x', 'run.1', 'a b', 'old', 'linked'):
                with self.subTest(name=name, how=how):
                    result = (self.ocr(f'--session {shlex.quote(name)}') if how == 'option'
                              else self.ocr(BATCH_OCR_SESSION_ID=name))
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(name, result.stderr)
        (self.pdfs / '.batch-ocr').chmod(0o555)
        self.addCleanup((self.pdfs / '.batch-ocr').chmod, 0o755)
        result = self.ocr(BATCH_OCR_SESSION_ID='one')
        self.assertEqual(result.returncode, 2)
        self.assertRegex(result.stderr, r'cannot make .*/\.batch-ocr/one')
        self.assertEqual(self.calls(), [])
        self.assertEqual(sorted(os.listdir(self.pdfs)), ['.batch-ocr', 'a.pdf', 'b.pdf'])
        self.assertEqual([str(one.relative_to(self.pdfs)) for one in self.pdfs.rglob('*') if one.is_file()
                          and one.suffix != '.pdf'], ['.batch-ocr/old/text/a/a.md'])
        self.assertEqual(old.read_text(), 'kept')
        self.assertEqual(os.listdir(self.root / 'elsewhere'), [])

    # spectra-scenario: batch-ocr-resume / A person reads a folder of PDFs / a symbolic link in place of .batch-ocr
    def test_a_symbolic_link_in_place_of_the_folder_of_the_sessions_stops_the_script(self):
        (self.root / 'elsewhere').mkdir()
        link = self.pdfs / '.batch-ocr'
        for target in ('elsewhere', 'not-there', 'my pdfs/.batch-ocr'):
            link.symlink_to(self.root / target)
            for command in ('batch-ocr', 'batch-ocr-resume'):
                for name in ('one', ''):
                    with self.subTest(target=target, command=command, name=name):
                        result = self.run_command(command, shlex.quote(str(self.pdfs)), BATCH_OCR_SESSION_ID=name)
                        self.assertEqual((result.returncode, self.calls()), (2, []))
                        self.assertRegex(result.stderr, r"'.*/my pdfs/\.batch-ocr' is a symbolic link")
            self.assertEqual(os.readlink(link), str(self.root / target))
            link.unlink()
        self.assertEqual(sorted(os.listdir(self.pdfs)), ['a.pdf', 'b.pdf'])
        self.assertEqual(os.listdir(self.root / 'elsewhere'), [])
        self.assertFalse((self.root / 'not-there').exists())

    # spectra-scenario: batch-ocr-resume / A person reads a folder of PDFs / runs in the same second
    def test_runs_in_the_same_second_get_their_own_session(self):
        (self.fakes / 'date').write_text("""#!/bin/bash
case "$1" in +%Y%m%d-%H%M%S) echo 20260507-143012 ;; *) exec /bin/date "$@" ;; esac
""")
        (self.fakes / 'date').chmod(0o755)
        for _ in range(3):
            result = self.ocr(BATCH_OCR_SESSION_ID='')
            self.assertEqual((result.returncode, result.stderr), (0, ''))
        names = ['20260507-143012', '20260507-143012-2', '20260507-143012-3']
        self.assertEqual(sorted(os.listdir(self.pdfs / '.batch-ocr')), names)
        self.assertIn(f'Session {names[2]} ended', (self.pdfs / '.batch-ocr' / names[2] / 'log').read_text())
        for result in (self.ocr(BATCH_OCR_SESSION_ID=names[0]), self.ocr(f'--session {names[0]}', BATCH_OCR_SESSION_ID='')):
            self.assertEqual(result.returncode, 2)                              # the person chose this name
            self.assertIn(names[0], result.stderr)
        self.assertEqual(sorted(os.listdir(self.pdfs / '.batch-ocr')), names)

    # spectra-scenario: batch-ocr-resume / bestocr cannot run / not installed, and not able to start
    def test_without_bestocr_nothing_starts(self):
        self.bestocr.rename(self.fakes / 'bestocr-mcp')
        for case in ('not installed', 'cannot start'):
            with self.subTest(case=case):
                if case == 'cannot start':
                    (self.fakes / 'bestocr-mcp').rename(self.bestocr)
                    (self.fakes / 'no-start').touch()
                result = self.ocr()
                self.assertEqual(result.returncode, 3)
                for part in ('bestocr', 'https://github.com/bestLocalAI/bestOCR/releases/latest/download/bestocr',
                             'bestocr.sha256', 'shasum -a 256', '~/bin/bestocr'):
                    self.assertIn(part, result.stderr)
                self.assertEqual(sorted(os.listdir(self.pdfs)), ['a.pdf', 'b.pdf'])

    # spectra-scenario: batch-ocr-resume / bestocr cannot run / in ~/bin only
    def test_bestocr_in_the_bin_of_the_home_folder_is_found(self):
        (self.root / 'bin').mkdir()
        self.bestocr.rename(self.root / 'bin/bestocr')
        self.assertEqual(self.ocr().returncode, 0)
        self.assertEqual(self.calls(), ['a', 'b'])

    # spectra-scenario: batch-ocr-resume / No page leaves this Mac / engines that are asked for
    def test_a_cloud_engine_is_not_accepted(self):
        for engine in ('cloud.claude', 'cloud.openai', 'cloud.gemini', 'Cloud.claude', 'cloud', 'new-engine', 'auto2', 'ext.', ''):
            for how in ('option', 'variable'):
                if (engine, how) == ('', 'variable'):               # an empty variable is no choice
                    continue
                with self.subTest(engine=engine, how=how):
                    result = (self.ocr(f"--engine '{engine}'") if how == 'option' else self.ocr(BATCH_OCR_ENGINE=engine))
                    self.assertEqual(result.returncode, 2)
                    self.assertIn('on this Mac', result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.ocr(BATCH_OCR_ENGINE='').returncode, 0)
        self.assertRegex((self.fakes / 'calls').read_text(), '--engine auto')

    # spectra-scenario: batch-ocr-resume / No page leaves this Mac / keys of the providers
    def test_bestocr_does_not_get_the_keys_of_the_cloud_engines(self):
        self.assertEqual(self.ocr(**dict.fromkeys(KEYS, 'secret-value')).returncode, 0)
        self.assertNotIn('secret-value', (self.fakes / 'env').read_text())
        self.assertRegex((self.fakes / 'calls').read_text(), '--engine auto')

    # spectra-scenario: batch-ocr-resume / No page leaves this Mac / an answer of an engine that is not on this Mac
    def test_an_answer_of_another_engine_stops_the_run(self):
        for engine, shown in (('cloud.new', r'cloud\.new'), ('Cloud.new', r'Cloud\.new'), ('new-engine', 'new-engine'),
                              ('ext.a",\n  "engineID" : "cloud.new', 'ext'), ('', 'does not name')):
            with self.subTest(engine=engine):
                (self.fakes / 'engine').write_text(engine)
                (self.fakes / 'calls').unlink(missing_ok=True)
                result = self.ocr()
                self.assertEqual(result.returncode, 1)
                self.assertRegex(result.stdout, rf'STOP: a\.pdf .*{shown}')
                self.assertEqual(self.calls(), ['a'])
                self.assertEqual(sorted(files(self.pdfs)), ['a.pdf', 'b.pdf'])

    # spectra-scenario: batch-ocr-resume / A PDF fails / the second try works
    def test_a_pdf_that_fails_first_is_whole_after_the_second_try(self):
        (self.fakes / 'fail').write_text('1')
        result = self.ocr()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.calls(), ['a', 'b', 'a'])
        self.assertEqual((self.pdfs / 'a.md').read_text(), 'text of a\n')
        self.assertRegex(result.stdout, r'Retry round: 1 PDF')
        self.assertIn('page 2', result.stdout)

    # spectra-scenario: batch-ocr-resume / A PDF fails / both tries fail
    def test_a_pdf_that_fails_twice_has_no_text_and_is_read_again_later(self):
        (self.fakes / 'fail').write_text('2')
        first = self.ocr()
        self.assertEqual(first.returncode, 1, first.stdout)
        self.assertFalse((self.pdfs / 'a.md').exists())
        self.assertEqual((self.pdfs / 'b.md').read_text(), 'text of b\n')
        self.assertRegex(first.stdout, rf'1 failed.*\n.*a\.pdf\n.*/batch-ocr-resume.*{re.escape(str(self.pdfs))}')
        self.assertEqual((self.pdfs / '.batch-ocr/one/permanent_failures.log').read_text(), f'{self.pdfs}/a.pdf\n')

        (self.fakes / 'calls').unlink()
        again = self.run_command('batch-ocr-resume', shlex.quote(str(self.pdfs)))
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(self.calls(), ['a'])
        self.assertEqual((self.pdfs / 'a.md').read_text(), 'text of a\n')
        self.assertEqual(sorted(os.listdir(self.pdfs / '.batch-ocr')), ['one', 'two'])

    # spectra-scenario: batch-ocr-resume / A PDF fails / no text
    def test_a_pdf_without_text_is_a_failure(self):
        for text in ('', '\n\n---\n\n'):
            with self.subTest(text=text):
                (self.fakes / 'text').write_text(text)
                result = self.ocr()
                self.assertEqual(result.returncode, 1)
                self.assertRegex(result.stdout, r'FAIL: a\.pdf .*no text')
                self.assertEqual(sorted(files(self.pdfs)), ['a.pdf', 'b.pdf'])

    # spectra-scenario: batch-ocr-resume / A PDF fails / a text that repeats itself
    def test_a_warning_of_bestocr_is_shown(self):
        (self.fakes / 'repeats').touch()
        self.assertRegex(self.ocr().stdout, r'OK: a\.pdf \(vision\).*repeat')

    # spectra-scenario: batch-ocr-resume / Files of the user and of an older version / files that are there
    def test_no_file_that_is_there_changes(self):
        for name in ('a/split-2024-results.png', 'a/split-1.png', 'a/page-1.png', 'a/page-2.png', 'a/page-1.png.md', 'b.md',
                     'b/notes.md', 'notes.md', '.batch-ocr/old/log', '.batch-ocr/old/failures.log'):
            path = self.pdfs / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f'mine: {name}')
        before, session = files(self.pdfs), (self.pdfs / '.batch-ocr/old/log').read_text()
        for command in ('batch-ocr', 'batch-ocr-resume'):
            self.assertEqual(self.run_command(command, shlex.quote(str(self.pdfs))).returncode, 0)
        self.assertEqual(files(self.pdfs), {**before, 'a.md': b'text of a\n'})
        self.assertEqual((self.pdfs / '.batch-ocr/old/log').read_text(), session)
        self.assertEqual(self.calls(), ['a'])

    # spectra-scenario: batch-ocr-resume / Files of the user and of an older version / a text that comes during the run
    def test_a_text_that_was_written_during_the_run_stays(self):
        (self.fakes / 'meanwhile').write_text('mine')
        result = self.ocr()
        self.assertEqual(result.returncode, 0)
        self.assertEqual((self.pdfs / 'a.md').read_text(), 'mine')
        self.assertRegex(result.stdout, rf'KEPT: a\.pdf .*{re.escape(str(self.pdfs))}/\.batch-ocr/one/text/a/a\.md')
        self.assertEqual((self.pdfs / '.batch-ocr/one/text/a/a.md').read_text(), 'text of a\n')

    # spectra-scenario: batch-ocr-resume / Files of the user and of an older version / a symbolic link without a text
    def test_a_symbolic_link_stays(self):
        (self.root / 'empty.md').touch()
        for name, target in (('a', 'not-there.md'), ('b', 'empty.md')):
            (self.pdfs / f'{name}.md').symlink_to(self.root / target)
        result = self.ocr()
        self.assertEqual(result.returncode, 1)
        self.assertRegex(result.stdout, r'FAIL: a\.pdf .*a\.md is a symbolic link')
        self.assertEqual(self.calls(), [])
        self.assertTrue((self.pdfs / 'a.md').is_symlink() and (self.pdfs / 'b.md').is_symlink())
        self.assertFalse((self.root / 'not-there.md').exists())

    # spectra-scenario: batch-ocr-resume / Files of the user and of an older version / a symbolic link that comes during the run
    def test_a_symbolic_link_that_was_made_during_the_run_stays(self):
        (self.pdfs / 'b.pdf').unlink()
        (self.root / 'empty.md').touch()
        for number, target in enumerate(('not-there.md', 'empty.md')):
            with self.subTest(target=target):
                (self.fakes / 'calls').unlink(missing_ok=True)
                (self.fakes / 'link').write_text(str(self.root / target))
                result = self.ocr(BATCH_OCR_SESSION_ID=f'link-{number}')
                self.assertEqual((result.returncode, self.calls()), (1, ['a']))
                text = self.pdfs / f'.batch-ocr/link-{number}/text/a/a.md'
                self.assertRegex(result.stdout, rf'FAIL: a\.pdf .*a\.md is a symbolic link.*{re.escape(str(text))}')
                self.assertEqual(text.read_text(), 'text of a\n')
                self.assertEqual(os.readlink(self.pdfs / 'a.md'), str(self.root / target))
                (self.pdfs / 'a.md').unlink()
        self.assertFalse((self.root / 'not-there.md').exists())
        self.assertEqual((self.root / 'empty.md').read_text(), '')

    # spectra-scenario: batch-ocr-resume / Files of the user and of an older version / a text that lacks pages
    def test_a_text_of_an_older_version_that_lacks_pages_is_named(self):
        pages = self.pdfs / 'a'
        pages.mkdir()
        for name in ('page-1.png', 'page-1.png.md', 'page-2.png', 'page-3.png', 'page-3.png.md', 'page-2-cover.png'):
            (pages / name).write_text(name)
        for name in ('a.md', 'b.md'):
            (self.pdfs / name).write_text('page 1')
        for path, time in ((pages / 'page-1.png.md', 100), (self.pdfs / 'a.md', 200), (pages / 'page-3.png.md', 300)):
            os.utime(path, (time, time))                # page 3 was read after the text was put together
        before = files(self.pdfs)
        result = self.ocr()
        self.assertEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r'CHECK: a\.md .*: page-2\.png page-3\.png \(')
        self.assertNotRegex(result.stdout, r'CHECK: b\.md')
        self.assertRegex(result.stdout, r'1 to check')
        self.assertEqual(files(self.pdfs), before)

        shutil.copytree(self.pdfs, self.root / 'copy')                          # what the line says: read it again
        (self.pdfs / 'a.md').rename(self.root / 'old a.md')
        self.assertRegex(self.ocr().stdout, r'OK: a\.pdf')
        self.assertNotIn('CHECK', self.ocr().stdout)
        shutil.rmtree(self.pdfs)
        shutil.copytree(self.root / 'copy', self.pdfs)

        (pages / 'page-2.png.md').write_text('page 2')
        os.utime(pages / 'page-2.png.md', (150, 150))
        os.utime(self.pdfs / 'a.md', (300, 300))                                # whole
        self.assertNotIn('CHECK', self.ocr().stdout)
        for name in ('page-1.png.md', 'page-2.png.md', 'page-3.png.md'):        # images of the user, not of batch-ocr
            (pages / name).unlink()
        self.assertNotIn('CHECK', self.ocr().stdout)

    # spectra-scenario: batch-ocr-resume / A person reads a folder of PDFs / names of folders and PDFs
    def test_any_name_of_a_folder_and_a_pdf(self):
        folder = self.root / ("che's \"$HOME\" `x` {} 考古題" + '長' * 60)
        folder.mkdir()
        name = "student's \"exam\" 100% \\n v1.2 " + '題' * 60
        for one in (name, 'log', '*'):
            (folder / f'{one}.pdf').touch()
        result = self.run_command('batch-ocr-resume', shlex.quote(str(folder)))
        self.assertEqual((result.returncode, result.stderr), (0, ''))
        for one in (name, 'log', '*'):
            self.assertEqual((folder / f'{one}.md').read_text(), f'text of {one}\n')

    # spectra-scenario: batch-ocr-resume / A person reads a folder of PDFs / no folder, a session id, or no PDF
    def test_without_a_folder_of_pdfs_nothing_runs(self):
        (self.root / 'empty').mkdir()
        for arguments, message in (('', 'Usage: batch-ocr.sh <dir-of-pdfs>'), ('empty', "no *.pdf in 'empty'"),
                                   ('20260507-1430', "'20260507-1430' is not a directory")):
            with self.subTest(arguments=arguments):
                result = self.run_command('batch-ocr-resume', arguments)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertEqual(self.calls(), [])
                self.assertEqual(sorted(os.listdir(self.root)), ['empty', 'fakes', 'my pdfs'])
                self.assertEqual(os.listdir(self.root / 'empty'), [])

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
            for part in ('把資料夾寫成完整的路徑', '用單引號包成一個參數', '結束碼 2 是參數、資料夾或 session 不能用', '把 script 說的原因告訴使用者'):
                self.assertIn(part, command_file(name))
        self.assertNotIn('session-id', command_file('batch-ocr-resume').split('\n---\n')[0])

    # spectra-scenario: batch-ocr-resume / A person asks how a session went / lines of the log
    def test_the_status_command_explains_each_line_of_the_log(self):
        (self.fakes / 'fail').write_text('2')
        self.ocr(BATCH_OCR_HOST='other-mac:1')
        log = (self.pdfs / '.batch-ocr/one/log').read_text()
        rows = re.findall(r'^\| `(  /|Retry round|\w+)', command_file('batch-ocr-status'), re.M)
        kind = re.compile('|'.join(map(re.escape, rows)))
        lines = re.findall(r'^\[\d{4}-[^]]*\] (.*)$', log, re.M)
        self.assertGreater(len(lines), 9)
        for line in lines:
            self.assertRegex(line, rf'^(?:{kind.pattern})')
        for text in re.findall(r'\blog "([^"]*)', (PLUGIN / 'scripts/batch-ocr.sh').read_text()):   # also what this run lacks
            self.assertRegex(text.replace('  $pdf', '  /a.pdf'), rf'^(?:{kind.pattern})')

    # spectra-scenario: batch-ocr-resume / A person asks how a session went / the newest session
    def test_the_status_command_takes_the_newest_session_by_its_time(self):
        self.ocr(BATCH_OCR_HOST='other-mac:1')
        first = (self.pdfs / '.batch-ocr/one/log').read_text().splitlines()[0]
        self.assertRegex(first, r'^\[\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4}\] ')   # also when a note comes first
        text = command_file('batch-ocr-status')
        for part in ('`<directory-of-pdfs>/.batch-ocr/*/log`', '第一行', '時間最晚的那一個', '不看 session 的名稱', '時間相同時,用名稱後面編號最大的'):
            self.assertIn(part, text)
        self.assertNotIn('名稱最大', text)

    # spectra-scenario: batch-ocr-resume / A person asks how a session went / symbolic links
    def test_the_status_command_looks_for_symbolic_links(self):
        text = command_file('batch-ocr-status')
        line, = re.findall(r'^```bash\n(.*)\n```$', text, re.M)
        place = "'<directory-of-pdfs>/"
        self.assertIn(place, line)
        look = lambda: subprocess.run(['/bin/bash', '-c', line.replace(place, shlex.quote(str(self.pdfs))[:-1] + '/')],
                                      capture_output=True, text=True).stdout.splitlines()
        self.assertEqual(look(), [])                                    # nothing ran here yet
        self.ocr()
        self.ocr()
        self.assertEqual(look(), [])
        sessions = self.pdfs / '.batch-ocr'
        (sessions / 'one/log').rename(self.root / 'log')
        (sessions / 'one/log').symlink_to(self.root / 'log')
        (sessions / 'linked').symlink_to(sessions / 'two')
        self.assertEqual(sorted(look()), [f'{sessions}/linked', f'{sessions}/one/log'])
        sessions.rename(self.root / 'elsewhere')
        sessions.symlink_to(self.root / 'elsewhere')
        self.assertEqual(look(), [str(sessions)])
        self.assertLess(text.index(line), text.index('用 Glob 找'))
        for part in ('沒有印出東西:照下面做', '說找不到 `.batch-ocr` 時,這個資料夾還沒有執行過', '印出 `.batch-ocr` 本身時停下', '告訴使用者它是捷徑',
                     '印出某個 session 的資料夾或它的 `log` 時,不讀那一個,並告訴使用者', '使用者指定的就是它時停下'):
            self.assertIn(part, text)

    # spectra-scenario: batch-ocr-resume / A person asks how a session went / options that the texts show
    def test_the_texts_show_only_options_that_the_script_takes(self):
        script = (PLUGIN / 'scripts/batch-ocr.sh').read_text()
        self.assertFalse((PLUGIN / 'scripts/ensure-tunnel.sh').exists())
        for path in (*PLUGIN.glob('commands/*.md'), PLUGIN / 'skills/batch-ocr/SKILL.md'):
            text = path.read_text()
            for hint in re.findall(r'^argument-hint: (.*)$', text, re.M) + re.findall(r'^/batch-ocr\S* .*$', text, re.M):
                for option in re.findall(r'--[a-z-]+', hint):
                    self.assertNotIn(option, ('--parallel', '--host', '--remote-host', '--model'), path)
                    self.assertIn(option, script, path)


if __name__ == '__main__':
    unittest.main()
