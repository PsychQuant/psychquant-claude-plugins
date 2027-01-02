"""Behavior tests for plugins/safari-browser/hooks/check-cli.sh (PsychQuant/safari-browser#280).

The hook runs at every session start and says whether the installed CLI is older than
the source checkout. It is run here as a real process against a throwaway HOME holding a
fake `~/bin/safari-browser` and a real, tiny git repository standing in for the checkout.
`curl`, `wget` and `gh` on PATH are shims that record every call and reach nothing: `curl` answers with
the headers that a test wrote, and without them it fails, as it does offline. `codesign` is a shim that
says how the fake CLI is signed. `git` is a shim that records every argument list before running the
real git, so a test can say what reached git.

macOS only (the hook uses BSD `stat -f` and `date -r`, as it always has).
"""
import os
import shutil
import signal
import socket
import stat
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / 'plugins/safari-browser/hooks/check-cli.sh'
REAL_GIT = shutil.which('git')

DAY = 86400
T0 = 1767225600  # 2026-01-01T00:00:00Z

GIT_ENV = {
    'GIT_CONFIG_GLOBAL': os.devnull,
    'GIT_CONFIG_SYSTEM': os.devnull,
    'GIT_AUTHOR_NAME': 't',
    'GIT_AUTHOR_EMAIL': 't@example.com',
    'GIT_COMMITTER_NAME': 't',
    'GIT_COMMITTER_EMAIL': 't@example.com',
}
# A caller's git environment (a hook exports these) would send the fixture's commits
# into another repository.
LEAKY_GIT_VARS = ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR',
                  'GIT_OBJECT_DIRECTORY', 'GIT_NAMESPACE')


def git(repo, *args, date=None):
    env = {k: v for k, v in os.environ.items() if k not in LEAKY_GIT_VARS}
    env.update(GIT_ENV)
    if date is not None:
        env['GIT_AUTHOR_DATE'] = env['GIT_COMMITTER_DATE'] = f'{date} +0000'
    result = subprocess.run([REAL_GIT, '-C', str(repo), *args], check=True,
                            capture_output=True, text=True, env=env)
    return result.stdout.strip()


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class CheckCliTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / 'home'
        self.binary = self.home / 'bin/safari-browser'
        self.checkout = self.home / 'Developer/safari-browser'
        self.binary.parent.mkdir(parents=True)
        self.checkout.parent.mkdir(parents=True)
        self.tmpdir = self.root / 'tmp'
        self.tmpdir.mkdir()
        self.network_log = self.root / 'network.log'
        self.git_log = self.root / 'git.log'
        self.shims = self.root / 'shims'
        self.shims.mkdir()
        self.answer = self.root / 'answer'     # the headers that github.com sends
        for tool in ('curl', 'wget', 'gh'):
            self.write_executable(self.shims / tool,
                                  f'#!/bin/sh\necho "{tool} $*" >> "{self.network_log}"\nexec cat "{self.answer}"\n')
        self.write_executable(self.shims / 'git',
                              f'#!/bin/sh\nfor a in "$@"; do printf \'%s\\n\' "$a"; done >> "{self.git_log}"\n'
                              f'exec "{REAL_GIT}" "$@"\n')

    @staticmethod
    def write_executable(path, text):
        path.write_text(text)
        path.chmod(path.stat().st_mode | stat.S_IXUSR)

    # --- the fake CLI ------------------------------------------------------------
    def install(self, behavior, age_days=None):
        """behavior: a version string, 'unsupported' (an old binary), 'hang',
        'ignore-term' (hangs and ignores SIGTERM), or 'grandchild' (hangs and leaves a
        child process of its own)."""
        pidfile = self.root / 'probe.pid'
        if behavior == 'unsupported':
            answer = 'echo "Error: Unknown option \'--version\'" >&2; exit 64'
        elif behavior == 'hang':
            answer = 'exec sleep 60'
        elif behavior == 'hang-pid':
            answer = f"echo $$ > '{pidfile}'; exec sleep 60"
        elif behavior == 'ignore-term':
            answer = f"trap '' TERM; echo $$ > '{pidfile}'; exec sleep 60"
        elif behavior == 'grandchild':
            answer = f"sleep 61 & echo $! > '{pidfile}'; sleep 62"
        else:
            answer = f"printf '%s\\n' '{behavior}'"
        self.install_script(answer, age_days)

    def install_script(self, answer, age_days=None):
        self.write_executable(self.binary, f'#!/bin/sh\necho "$*" >> "{self.root}/cli.log"\n'
                              f'case "$1" in\n  --version) {answer} ;;\nesac\nexit 0\n')
        if age_days is not None:
            stamp = T0 + age_days * DAY
            os.utime(self.binary, (stamp, stamp))

    def probe_pid(self):
        """The process number that the fake CLI wrote, or None when it has not come that far."""
        pidfile = self.root / 'probe.pid'
        text = pidfile.read_text().strip() if pidfile.exists() else ''
        return int(text) if text else None

    # The hook stops asking after GIVES_UP seconds. On a very busy machine the fake CLI can need longer than that to start
    # (#198); then the hook did what it should, and there is nothing to look at. So these two try again, and in the end
    # skip the test: it says nothing about the hook. A hook that stops asking earlier is a failure.
    def assert_waited(self, seconds):
        self.assertGreaterEqual(seconds, GIVES_UP, 'the hook gave up too early')

    def run_hook_until_the_probe_ran(self):
        for _ in range(ATTEMPTS):
            out = self.run_hook()
            self.assert_waited(self.elapsed)
            if self.probe_pid():
                return out
        self.skipTest('not tested: the fake CLI did not start before the hook gave up, %d times' % ATTEMPTS)

    def hook_during_the_probe(self):
        """A running hook, in a process group of its own, whose probe has started and will go on for a while."""
        for _ in range(ATTEMPTS):
            started = time.monotonic()
            hook = subprocess.Popen([str(HOOK)], env=self.environment(), stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, start_new_session=True)
            while hook.poll() is None:
                waited = time.monotonic() - started
                if self.probe_pid() and waited < GIVES_UP - 1:
                    return hook
                if waited > BOUND:
                    os.killpg(hook.pid, signal.SIGKILL)
                    hook.wait()
                    self.fail(f'the hook did not finish within {BOUND} s')
                time.sleep(0.05)
            self.assert_waited(time.monotonic() - started)
            (self.root / 'probe.pid').unlink(missing_ok=True)
        self.skipTest('not tested: the fake CLI started too late, %d times' % ATTEMPTS)

    # --- the fake checkout ---------------------------------------------------------
    def make_checkout(self, history):
        """history: kinds in order, 'code' (touches Sources/) or 'docs'. Commit i is
        dated T0 + i days. The first commit is tagged v1.0.0. Returns the full hashes."""
        self.checkout.mkdir(exist_ok=True)
        git(self.checkout, 'init', '-q', '-b', 'main', '.')
        hashes = []
        for i, kind in enumerate(history):
            path = self.checkout / ('Sources/a.swift' if kind == 'code' else 'docs/readme.md')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f'{i}\n')
            git(self.checkout, 'add', '-A')
            git(self.checkout, '-c', 'commit.gpgsign=false', 'commit', '-q', '-m', f'{kind} {i}', date=T0 + i * DAY)
            hashes.append(git(self.checkout, 'rev-parse', 'HEAD'))
            if i == 0:
                git(self.checkout, 'tag', 'v1.0.0')
        return hashes

    def side_commit(self, base, day):
        """A code commit on a branch `side` off `base`, dated T0 + day; back on main afterwards."""
        git(self.checkout, 'checkout', '-q', '-b', 'side', base)
        (self.checkout / 'Sources/a.swift').write_text('side\n')
        git(self.checkout, '-c', 'commit.gpgsign=false', 'commit', '-q', '-am', 'side work', date=T0 + day * DAY)
        side = git(self.checkout, 'rev-parse', 'HEAD')
        git(self.checkout, 'checkout', '-q', 'main')
        return side

    def gnu_tools_first(self):
        """GNU coreutils before the tools of the system on PATH: `stat -f` and `date -r` mean something else there."""
        self.write_executable(self.shims / 'stat', '#!/bin/sh\necho "  File: \\"$3\\""; exit 1\n')
        self.write_executable(self.shims / 'date', '#!/bin/sh\n[ "$1" != -r ] || { echo "date: $2: No such file" >&2; exit 1; }\n'
                              'exec /bin/date "$@"\n')

    # --- running the hook -----------------------------------------------------------
    def environment(self, **extra):
        return {'HOME': str(self.home), 'PATH': f'{self.shims}:{os.environ["PATH"]}',
                'LANG': 'C', 'TMPDIR': str(self.tmpdir), **GIT_ENV, **extra}

    def run_hook(self, **extra):
        started = time.monotonic()
        try:
            result = subprocess.run([str(HOOK)], env=self.environment(**extra), capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            self.fail('the hook did not finish within 30 s: a session start would hang')
        self.elapsed = time.monotonic() - started
        self.stderr = result.stderr
        self.assertEqual(result.returncode, 0, 'the hook must never fail a session start')
        return result.stdout

    def network_calls(self):
        return self.network_log.read_text() if self.network_log.exists() else ''

    def git_args(self):
        return self.git_log.read_text().splitlines() if self.git_log.exists() else []


# Seconds. The hook gives up on a version probe after 3 to 4, and the fake CLI hangs for 60. A limit just above 4 also
# fails when the machine is busy (#189). This one fails when the hook has not finished after 20 s, whatever the reason.
BOUND = 20
GIVES_UP = 3    # the earliest moment at which the hook may stop asking
ATTEMPTS = 3

CODE_DOCS_CODE_DOCS_CODE = ['code', 'docs', 'code', 'docs', 'code']


class NotInstalled(CheckCliTestCase):
    def test_says_so_and_still_exits_zero(self):
        out = self.run_hook()
        self.assertIn('not found at', out)
        self.assertIn('make install-signed', out)


class FreshnessFromTheBuildCommit(CheckCliTestCase):
    """The binary says which commit it was built from; compare that with the checkout."""

    def test_first_line_shows_the_version(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v1.0.0-4-g{hashes[4][:7]}')
        first = self.run_hook().splitlines()[0]
        self.assertIn(str(self.binary), first)
        self.assertIn(f'v1.0.0-4-g{hashes[4][:7]}', first)

    def test_built_from_the_current_commit_is_silent(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v1.0.0-4-g{hashes[4][:7]}')
        self.assertNotIn('⬆️', self.run_hook())

    def test_counts_only_commits_that_touch_compiled_code(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)  # after commit 0: code, docs, code, docs, code
        self.install(f'v1.0.0-0-g{hashes[0][:7]}')
        out = self.run_hook()
        self.assertIn('⬆️', out)
        self.assertIn('2 commits touching the compiled code', out)  # not 4

    def test_a_single_commit_is_not_pluralised(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v1.0.0-2-g{hashes[2][:7]}')
        self.assertIn('1 commit touching the compiled code', self.run_hook())

    def test_commits_after_the_build_that_only_touch_docs_do_not_warn(self):
        hashes = self.make_checkout(['code', 'docs', 'docs'])
        self.install(f'v1.0.0-0-g{hashes[0][:7]}')
        self.assertNotIn('⬆️', self.run_hook())

    def test_a_release_built_exactly_on_its_tag_is_resolved_through_the_tag(self):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install('v1.0.0')
        out = self.run_hook()
        self.assertIn('2 commits touching the compiled code', out)

    def test_a_dirty_suffix_is_shown_and_does_not_break_the_lookup(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v1.0.0-4-g{hashes[4][:7]}-dirty')
        out = self.run_hook()
        self.assertIn('-dirty', out.splitlines()[0])
        self.assertNotIn('⬆️', out)

    def test_the_hash_alone_decides_when_the_tag_is_unknown_to_the_checkout(self):
        # git resolves `<anything>-<n>-g<hash>` by the hash; the tag name and the count
        # are not consulted, so a tag the checkout lacks does not matter
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v0.9.0-3-g{hashes[0][:7]}')
        self.assertIn('2 commits touching the compiled code', self.run_hook())

    def test_the_hash_alone_decides_with_a_dirty_suffix_too(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v0.9.0-3-g{hashes[0][:7]}-dirty')
        self.assertIn('2 commits touching the compiled code', self.run_hook())

    def test_a_build_exactly_on_a_tag_with_uncommitted_changes_still_resolves(self):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install('v1.0.0-dirty')
        out = self.run_hook()
        self.assertIn('v1.0.0-dirty', out.splitlines()[0])
        self.assertIn('2 commits touching the compiled code', out)

    def test_a_bare_commit_hash_is_understood(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(hashes[2][:7])
        self.assertIn('1 commit touching the compiled code', self.run_hook())

    def test_a_bare_commit_hash_with_a_dirty_suffix_is_understood(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'{hashes[2][:7]}-dirty')
        self.assertIn('1 commit touching the compiled code', self.run_hook())

    def test_a_dirty_build_is_not_told_as_fact_that_the_fixes_are_missing(self):
        # edit, `make install` (the binary says -dirty), then commit: the commits after
        # the build commit may well be in the binary already
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v1.0.0-2-g{hashes[2][:7]}-dirty')
        out = self.run_hook()
        self.assertIn('1 commit touching the compiled code', out)
        self.assertIn('uncommitted changes', out)
        self.assertNotIn('Fixes merged since the build are not in the installed binary', out)

    def test_the_stale_message_keeps_the_install_hint(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v1.0.0-0-g{hashes[0][:7]}')
        self.assertIn('make install-signed', self.run_hook())


class WhenTheCommitsCannotBeComparedFileTimesStillDecide(CheckCliTestCase):
    """A build commit the checkout cannot place is said so, and the file-time signal the
    hook used before #280 still decides: a build from a branch that was squash-merged,
    rebased or amended can never become an ancestor of HEAD, and must still be warned
    about once code has landed after it."""

    def test_a_build_from_a_squash_merged_branch_still_warns(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)          # main: code on days 0, 2, 4
        side = self.side_commit(hashes[0], day=1)                       # built from here on day 1
        self.install(f'v1.0.0-1-g{side[:7]}', age_days=1)
        out = self.run_hook()
        self.assertIn('not in the history', out)
        self.assertIn('⬆️', out)
        self.assertIn('older than its source', out)

    def test_a_build_whose_code_landed_unchanged_by_squash_is_not_called_stale(self):
        # install from a PR branch, then the PR is squash-merged with the same code:
        # the binary has exactly HEAD's code, though its commit is not in HEAD's history
        self.make_checkout(['code', 'docs'])                            # main: day 0, day 1
        side = self.side_commit(git(self.checkout, 'rev-parse', 'HEAD'), day=2)
        (self.checkout / 'Sources/a.swift').write_text('side\n')        # the squash: same code
        git(self.checkout, '-c', 'commit.gpgsign=false', 'commit', '-q', '-am', 'squashed', date=T0 + 3 * DAY)
        (self.checkout / 'docs/readme.md').write_text('later docs\n')    # docs move on; the code does not
        git(self.checkout, '-c', 'commit.gpgsign=false', 'commit', '-q', '-am', 'docs', date=T0 + 4 * DAY)
        self.install(f'v1.0.0-2-g{side[:7]}', age_days=2)               # built before the squash commit
        out = self.run_hook()
        self.assertNotIn('⬆️', out)

    def test_a_build_commit_gone_from_the_checkout_still_warns(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        side = self.side_commit(hashes[0], day=1)
        git(self.checkout, 'branch', '-q', '-D', 'side')
        git(self.checkout, 'reflog', 'expire', '--expire=now', '--all')
        git(self.checkout, 'gc', '-q', '--prune=now')
        self.install(f'v1.0.0-1-g{side[:7]}', age_days=1)
        out = self.run_hook()
        self.assertIn('not in', out)
        self.assertIn('⬆️', out)
        self.assertIn('older than its source', out)

    def test_an_unknown_commit_with_a_new_file_is_not_called_stale(self):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install('v1.0.0-9-gdeadbee')                               # file is from today
        out = self.run_hook()
        self.assertIn('not in', out)
        self.assertNotIn('⬆️', out)

    def test_another_branch_with_a_new_file_is_not_called_stale(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        side = self.side_commit(hashes[0], day=9)
        git(self.checkout, 'checkout', '-q', hashes[4])                 # detached on the main line
        self.install(f'v1.0.0-1-g{side[:7]}')
        out = self.run_hook()
        self.assertIn('not in the history', out)
        self.assertNotIn('⬆️', out)

    def test_a_build_newer_than_the_checkout_says_the_checkout_is_behind(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        git(self.checkout, 'checkout', '-q', hashes[2])                 # the checkout is behind the build
        self.install(f'v1.0.0-4-g{hashes[4][:7]}')
        out = self.run_hook()
        self.assertIn('newer than', out)
        self.assertNotIn('another branch', out)
        self.assertNotIn('⬆️', out)


class UntrustedVersionOutput(CheckCliTestCase):
    """Whatever `--version` prints is shown to the user and partly passed to git."""

    def test_option_shaped_output_is_ignored_and_never_reaches_git(self):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install('--output=/tmp/pwned-by-check-cli')
        out = self.run_hook()
        self.assertNotIn('pwned-by-check-cli', out)
        self.assertFalse(any('pwned-by-check-cli' in a for a in self.git_args()))

    def test_ref_syntax_in_a_version_never_reaches_git(self):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        for weird in ('v1.0.0@{1}', 'v1.0.0^', 'v1.0.0~1', 'v1.0.0:Sources'):
            with self.subTest(version=weird):
                self.git_log.unlink(missing_ok=True)
                self.install(weird)
                out = self.run_hook()
                self.assertNotIn(weird, out)
                self.assertFalse(any(weird in a for a in self.git_args()), self.git_args())

    def test_a_short_hex_string_is_not_taken_for_a_commit(self):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install('abc12')                                           # 5 hex digits: not a describe hash
        out = self.run_hook()
        self.assertNotIn('built from abc12', out)
        self.assertFalse(any(a.startswith('abc12') for a in self.git_args()))

    def test_only_the_first_line_is_read(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install_script(f"printf 'v1.0.0-0-g{hashes[0][:7]}\\nGARBAGE\\n'")
        out = self.run_hook()
        self.assertNotIn('GARBAGE', out)
        self.assertIn('2 commits touching the compiled code', out)

    def test_a_version_printed_before_a_failure_is_not_trusted(self):
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install_script(f"printf 'v1.0.0-0-g{hashes[0][:7]}\\n'; exit 3", age_days=1)
        out = self.run_hook()
        self.assertNotIn(hashes[0][:7], out)
        self.assertIn('older than its source', out)                     # the file-time signal decided

    def test_a_huge_first_line_is_cheap_and_not_shown(self):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install('v1' + 'a' * 200000, age_days=1)
        out = self.run_hook()
        self.assertLess(self.elapsed, BOUND, 'a long version line made the hook slow')
        self.assertLess(len(out), 2000)
        self.assertIn('older than its source', out)


class BoundedVersionProbe(CheckCliTestCase):
    """`--version` runs at every session start, so it must cost seconds at most, leave
    no process and no temp file behind, and print nothing on stderr."""

    def stale_install(self, behavior):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)  # last code commit is day 4
        self.install(behavior, age_days=1)             # binary is from day 1

    def test_a_binary_that_hangs_falls_back_within_the_bound(self):
        self.stale_install('hang')
        out = self.run_hook()
        self.assertLess(self.elapsed, BOUND, 'the hook waited for a hung binary')
        self.assertIn('older than its source', out)

    def test_a_binary_that_ignores_sigterm_is_still_bounded_and_killed(self):
        self.stale_install('ignore-term')
        out = self.run_hook_until_the_probe_ran()
        self.assertLess(self.elapsed, BOUND, 'the hook waited for a binary that ignores SIGTERM')
        self.assertIn('older than its source', out)
        pid = self.probe_pid()
        time.sleep(0.3)
        self.assertFalse(alive(pid), 'the version probe outlived the hook')

    def test_a_child_of_the_probe_is_killed_too(self):
        self.stale_install('grandchild')
        self.run_hook_until_the_probe_ran()
        pid = self.probe_pid()
        time.sleep(0.3)
        self.assertFalse(alive(pid), "the probe's own child outlived the hook")

    def test_a_hook_interrupted_during_the_probe_leaves_nothing_behind(self):
        # what a session-start timeout does: TERM to the hook's process group while the
        # probe is still running
        self.stale_install('hang-pid')
        hook = self.hook_during_the_probe()
        os.killpg(hook.pid, signal.SIGTERM)
        hook.wait(timeout=BOUND)
        time.sleep(0.5)
        self.assertFalse(alive(self.probe_pid()), 'the probe outlived an interrupted hook')
        self.assertEqual(list(self.tmpdir.iterdir()), [])

    def test_the_probe_dies_on_its_own_when_the_hook_is_killed_outright(self):
        # SIGKILL leaves no trap to run; the probe must still not outlive its own deadline
        self.stale_install('hang-pid')
        hook = self.hook_during_the_probe()
        os.killpg(hook.pid, signal.SIGKILL)
        hook.wait(timeout=BOUND)
        pid = self.probe_pid()
        for _ in range(BOUND * 10):
            if not alive(pid):
                break
            time.sleep(0.1)
        self.assertFalse(alive(pid), f'the probe outlived a SIGKILLed hook by more than {BOUND} s')

    def test_no_temp_file_is_left_behind_and_stderr_stays_quiet(self):
        for behavior in ('unsupported', 'hang', 'grandchild'):
            with self.subTest(behavior=behavior):
                if not self.checkout.exists():
                    self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
                self.install(behavior, age_days=1)
                self.run_hook()
                self.assertEqual(list(self.tmpdir.iterdir()), [])
                self.assertEqual(self.stderr, '')


class FallbackToFileTimes(CheckCliTestCase):
    """Binaries from before --version (#278), or built without git, keep the old signal."""

    def stale_install(self, behavior):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)  # last code commit is day 4
        self.install(behavior, age_days=1)             # binary is from day 1

    def test_unknown_version_uses_file_times(self):
        self.stale_install('unknown')
        out = self.run_hook()
        self.assertIn('⬆️', out)
        self.assertIn('older than its source', out)

    def test_a_binary_that_rejects_the_flag_uses_file_times(self):
        self.stale_install('unsupported')
        out = self.run_hook()
        self.assertIn('⬆️', out)
        self.assertIn('older than its source', out)

    # spectra-scenario: safari-browser-source-check / The program cannot say which commit it was built from / GNU tools first on PATH
    def test_gnu_tools_first_on_path(self):
        self.gnu_tools_first()
        self.stale_install('unknown')
        self.assertIn('older than its source (binary 2026-01-02 08:00, source 2026-01-05 08:00)', self.run_hook(TZ='Asia/Taipei'))
        self.assertEqual(self.stderr, '')

    def test_a_binary_newer_than_the_source_is_silent(self):
        self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install('unsupported', age_days=30)
        self.assertNotIn('⬆️', self.run_hook())


OCCUPIED = 'something else is in that place, or it cannot be read or written'
DETOUR = 'the path has . or .. after a directory that does not exist'


class SourceDirectory(CheckCliTestCase):
    """SAFARI_BROWSER_SOURCE_DIR names the checkout (#167)."""
    TWO = '2 commits touching the compiled code'

    def checkout_elsewhere(self):
        self.checkout = self.home / 'my projects/browser'
        self.checkout.parent.mkdir()
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        self.install(f'v1.0.0-0-g{hashes[0][:7]}')

    # spectra-scenario: safari-browser-source-check / The checkout is not in the default place / checkout in another place
    def test_checkout_in_another_place(self):
        self.checkout_elsewhere()
        for named in (str(self.checkout), '~/my projects/browser'):
            with self.subTest(named=named):
                out = self.run_hook(SAFARI_BROWSER_SOURCE_DIR=named)
                self.assertIn(self.TWO, out)
                self.assertIn(f'in {self.checkout}:', out)

    # spectra-scenario: safari-browser-source-check / The checkout is not in the default place / the variable wins over the default place
    def test_the_variable_wins_over_the_default_place(self):
        hashes = self.make_checkout(['code', 'code'])
        self.checkout_elsewhere()                       # its first commit is the same one: same content, date and author
        self.assertEqual(git(self.checkout, 'rev-list', '--max-parents=0', 'HEAD'), hashes[0])
        self.assertIn(self.TWO, self.run_hook(SAFARI_BROWSER_SOURCE_DIR=str(self.checkout)))
        self.assertIn('1 commit touching the compiled code', self.run_hook(SAFARI_BROWSER_SOURCE_DIR=''))

    # spectra-scenario: safari-browser-source-check / The checkout is not in the default place / linked worktree
    def test_linked_worktree(self):
        self.checkout_elsewhere()
        linked = self.home / 'linked'
        git(self.checkout, 'worktree', 'add', '-q', '--detach', str(linked))
        self.assertTrue((linked / '.git').is_file())
        self.assertIn(self.TWO, self.run_hook(SAFARI_BROWSER_SOURCE_DIR=str(linked)))

    def last_arguments(self, command):
        """The last argument of the printed command as bash and as zsh read it, without the settings of whoever runs the test."""
        told = [subprocess.run([shell, '-c', 'git() { printf "%s\\n" "$@"; }; ' + command], env=self.environment(),
                               capture_output=True, text=True) for shell in ('/bin/bash', '/bin/zsh')]
        return [run.stdout.splitlines()[-1] if run.stdout else run.stderr for run in told]

    # spectra-scenario: safari-browser-source-check / There is no checkout / clone command
    def test_clone_command(self):
        self.make_checkout(['code'])                    # git clones this instead of the address on GitHub
        clones = {'GIT_CONFIG_COUNT': '1', 'GIT_CONFIG_KEY_0': f'url.{self.checkout}.insteadOf',
                  'GIT_CONFIG_VALUE_0': 'git@github.com:PsychQuant/safari-browser.git', 'GIT_SSH_COMMAND': '/usr/bin/false'}
        home = self.root / 'h $HOME 王'
        for exists in (False, True):
            for place, extra in ((home / 'Developer/safari-browser', {}),
                                 (home / 'my projects/browser', {'SAFARI_BROWSER_SOURCE_DIR': '~/my projects/browser'})):
                with self.subTest(place=place, exists=exists):
                    if exists:
                        place.mkdir(parents=True)
                    out = self.run_hook(HOME=str(home), LANG='en_US.UTF-8', **extra)
                    command, = [line for line in out.splitlines() if 'git clone' in line]
                    self.assertEqual(self.last_arguments(command), [str(place)] * 2, command)
                    cloned = subprocess.run(['/bin/bash', '-c', command], env=self.environment(**clones), capture_output=True, text=True)
                    self.assertEqual(cloned.returncode, 0, cloned.stderr)
                    self.assertTrue((place / '.git').is_dir())
                    shutil.rmtree(place)

    # spectra-scenario: safari-browser-source-check / There is no checkout / place with other files
    def test_place_with_other_files(self):
        for name in ('Makefile', '.DS_Store', None):    # None: a file in the place of the directory
            for place, extra in ((self.home / 'Developer/safari-browser', {}),
                                 (self.home / 'my projects/browser', {'SAFARI_BROWSER_SOURCE_DIR': '~/my projects/browser'})):
                with self.subTest(name=name, place=place):
                    occupied = place / name if name else place
                    occupied.parent.mkdir(parents=True, exist_ok=True)
                    occupied.write_text('mine')
                    out = self.run_hook(**extra)
                    self.assertIn(f'no checkout in {place}, and this is no place to clone into: {OCCUPIED}.\n', out)
                    self.assertIn('set SAFARI_BROWSER_SOURCE_DIR to it', out)
                    self.assertIn('make install-signed', out)
                    # no command names it
                    naming, = [line for line in out.splitlines() if '/'.join(place.parts[-2:]) in line.replace('\\', '')]
                    self.assertIn('no checkout in', naming)
                    self.assertEqual(occupied.read_text(), 'mine')
                    shutil.rmtree(place) if name else place.unlink()

    # spectra-scenario: safari-browser-source-check / There is no checkout / place that git cannot use
    def test_place_that_git_cannot_use(self):
        self.make_checkout(['code'])
        places = self.root / 'places'
        for name, mode in (('locked', 0o000), ('unlisted', 0o300), ('unwritable', 0o500), ('above', 0o600)):
            (places / name).mkdir(parents=True)
            if mode < 0o500:
                (places / name / 'Makefile').write_text('mine')
            (places / name).chmod(mode)
            self.addCleanup((places / name).chmod, 0o700)
        (places / 'file').write_text('mine')
        (places / 'link').symlink_to(places / 'nowhere')
        for place in ('locked', 'unlisted', 'unwritable', 'above/browser', 'file/', 'file/browser', 'link', 'link/browser',
                      'file/..', 'link/..', 'unwritable/new/..', 'above/new/..'):
            with self.subTest(place=place):
                self.assert_git_refuses(f'{places}/{place}')
                self.assert_asks_for_another_place(f'{places}/{place}', OCCUPIED)

    def assert_git_refuses(self, place):
        cloned = subprocess.run(['git', 'clone', '-q', str(self.checkout), place], env=self.environment(), capture_output=True, text=True)
        self.assertNotEqual(cloned.returncode, 0)

    def assert_asks_for_another_place(self, place, why):
        out = self.run_hook(SAFARI_BROWSER_SOURCE_DIR=place)
        self.assertIn(f'no checkout in {place}, and this is no place to clone into: {why}.\n', out)
        self.assertEqual(out.count(place), 1, out)          # no command names it

    # spectra-scenario: safari-browser-source-check / There is no checkout / way back out of a missing directory
    def test_way_back_out_of_a_missing_directory(self):
        self.make_checkout(['code'])
        (self.root / 'full/something').mkdir(parents=True)
        for end, git_refuses in (('/..', True), ('/.', True), ('/../', True), ('//..', True), ('/deeper/..', True),
                                 ('/./browser', False), ('/../browser', False), ('/../full', False)):
            with self.subTest(end=end):
                place = f'{self.root}/new{end}'
                self.assert_asks_for_another_place(place, DETOUR)
                if git_refuses:
                    self.assert_git_refuses(place)
                    shutil.rmtree(self.root / 'new')        # git left it
        place = f'{self.tmpdir}/../browser'                  # that directory is there
        self.assertIn(f'git clone git@github.com:PsychQuant/safari-browser.git {place}\n', self.run_hook(SAFARI_BROWSER_SOURCE_DIR=place))

    # spectra-scenario: safari-browser-source-check / There is no checkout / place that starts with a dash
    def test_place_that_starts_with_a_dash(self):
        out = self.run_hook(SAFARI_BROWSER_SOURCE_DIR='-R')
        self.assertIn('git clone git@github.com:PsychQuant/safari-browser.git ./-R', out)

    # spectra-scenario: safari-browser-source-check / There is no checkout / relative place that a shell would expand
    def test_relative_place_that_a_shell_would_expand(self):
        for named in ('~root', '~nobody-has-this-name', '~+', '=ls', 'a=~', 'plain'):
            with self.subTest(named=named):
                out = self.run_hook(SAFARI_BROWSER_SOURCE_DIR=named)
                command, = [line for line in out.splitlines() if 'git clone' in line]
                self.assertEqual(self.last_arguments(command), [f'./{named}'] * 2, command)

    # spectra-scenario: safari-browser-source-check / There is no checkout / the home directory as the place
    def test_the_home_directory_as_the_place(self):
        out = self.run_hook(SAFARI_BROWSER_SOURCE_DIR='~')
        self.assertIn(f'no checkout in {self.home},', out)
        self.assertEqual([line for line in out.splitlines() if 'git clone' in line],
                         ['     git clone git@github.com:PsychQuant/safari-browser.git <directory>'])
        self.checkout = self.home
        hashes = self.make_checkout(['code', 'code'])
        self.install(f'v1.0.0-0-g{hashes[0][:7]}')
        self.assertIn('1 commit touching the compiled code', self.run_hook(SAFARI_BROWSER_SOURCE_DIR='~'))

    # spectra-scenario: safari-browser-source-check / There is no checkout / named place without a checkout
    def test_named_place_without_a_checkout(self):
        self.install('v1.0.0')
        (self.home / 'empty').mkdir()
        for place in (self.home / 'missing', self.home / 'empty'):
            with self.subTest(place=place):
                out = self.run_hook(SAFARI_BROWSER_SOURCE_DIR=str(place))
                self.assertIn(f'SAFARI_BROWSER_SOURCE_DIR is {place}', out)
                self.assertIn('did not compare', out)

    # spectra-scenario: safari-browser-source-check / There is no checkout / default place without a checkout
    def test_default_place_without_a_checkout(self):
        self.install('v1.0.0')
        for extra in ({}, {'SAFARI_BROWSER_SOURCE_DIR': ''}):
            with self.subTest(extra=extra):
                self.assertEqual(self.run_hook(**extra).splitlines(), [f'✓ safari-browser installed: {self.binary} (v1.0.0)'])


MANUAL = 'install it by hand: https://github.com/PsychQuant/safari-browser#install-a-release-binary-280'
SELF_UPDATE = 'run: safari-browser self-update'
RELEASE_TEAM = 'Developer ID Application: T (6W377FS7BS)'


class LatestRelease(CheckCliTestCase):
    """What the hook says about the latest release, and how often it asks (#155)."""
    def setUp(self):
        super().setUp()
        self.cache = self.home / '.cache/safari-browser/latest-release'
        self.sign(f'Authority={RELEASE_TEAM}')

    def sign(self, line):
        """What codesign says about the installed program. The real one names the signer only with -dvv."""
        self.write_executable(self.shims / 'codesign', f'#!/bin/sh\n[ "$*" != "-dvv {self.binary}" ] || echo "{line}" >&2\n')

    def release(self, version, repository='PsychQuant/safari-browser', first=''):
        self.answer.write_text(f'{first}HTTP/2 302 \r\nlocation: https://github.com/{repository}/releases/tag/{version}\r\n\r\n'
                               'HTTP/2 200 \r\ncontent-type: text/html\r\n\r\n')

    def hint(self, out):
        return [line for line in out.splitlines() if 'available' in line]

    def asked(self):
        return len(self.network_calls().splitlines())

    # spectra-scenario: safari-browser-release-check / There is a newer release / the command that works
    def test_newer_release(self):
        self.release('v2.10.0')
        for installed, authority, how in (('v2.7.0', RELEASE_TEAM, MANUAL),      # it has no self-update
                                          ('v2.7.0-12-g0123abc', RELEASE_TEAM, MANUAL),
                                          ('v2.8.0', RELEASE_TEAM, SELF_UPDATE),
                                          ('v2.9.0-3-g0123abc-dirty', RELEASE_TEAM, SELF_UPDATE),
                                          ('v2.9.0', 'Developer ID Application: O (OTHERTEAM1)', MANUAL),
                                          ('v2.9.0', 'Apple Development: T (6W377FS7BS)', MANUAL)):
            with self.subTest(installed=installed, authority=authority):
                self.install(installed)
                self.sign(f'Authority={authority}')
                self.assertEqual(self.hint(self.run_hook()),
                                 [f'⬆️  safari-browser v2.10.0 available (installed {installed}) — {how}'])
        self.sign('Signature=adhoc')
        self.assertEqual(len([line for line in self.hint(self.run_hook()) if MANUAL in line]), 1)

    # spectra-scenario: safari-browser-release-check / There is a newer release / another first number
    def test_a_release_with_another_first_number_can_need_changed_scripts(self):
        self.install('v2.9.0')
        for latest, lines in (('v2.10.0', 2), ('v3.0.0', 3), ('v10.0.0', 3)):
            with self.subTest(latest=latest):
                shutil.rmtree(self.cache.parent, ignore_errors=True)
                self.release(latest)
                out = self.run_hook().splitlines()
                self.assertEqual(len(out), lines)
                self.assertEqual(out[1], f'⬆️  safari-browser {latest} available (installed v2.9.0) — {SELF_UPDATE}')
                if lines == 3:
                    self.assertIn('scripts that use it can need changes', out[2])
                    self.assertIn('https://github.com/PsychQuant/safari-browser/blob/main/CHANGELOG.md', out[2])
        self.install('v3.0.0')
        self.cache.write_text('3.1.0\n')
        self.assertEqual(len(self.run_hook().splitlines()), 2)

    # spectra-scenario: safari-browser-release-check / There is a newer release / the repository has another name now
    def test_the_repository_has_another_name_now(self):
        self.install('v2.9.0')
        for repository in ('PsychQuant/new-name', 'new-owner/safari-browser'):      # renamed, and transferred
            with self.subTest(repository=repository):
                shutil.rmtree(self.cache.parent, ignore_errors=True)
                self.release('v2.10.0', repository, first='HTTP/2 301 \r\nlocation: '
                             f'https://github.com/{repository}/releases/latest\r\n\r\n')
                self.assertEqual(self.hint(self.run_hook()), [f'⬆️  safari-browser v2.10.0 available (installed v2.9.0) — {SELF_UPDATE}'])

    # spectra-scenario: safari-browser-release-check / There is a newer release / the program stays as it is
    def test_the_program_is_only_asked_for_its_version(self):
        self.release('v2.10.0')
        self.install('v2.9.0')
        before = self.binary.read_bytes()
        self.assertIn(SELF_UPDATE, self.run_hook())
        self.assertEqual((self.root / 'cli.log').read_text(), '--version\n')
        self.assertEqual(self.binary.read_bytes(), before)

    # spectra-scenario: safari-browser-release-check / There is a newer release / not older than the release
    def test_no_newer_release(self):
        self.release('v2.9.0')
        for installed in ('v2.9.0', 'v2.9.0-dirty', 'v2.9.0-35-g5951ff4', 'v2.10.0', 'v3.0.0-1-g0123abc'):
            with self.subTest(installed=installed):
                self.install(installed)
                self.assertEqual(self.run_hook().splitlines(), [f'✓ safari-browser installed: {self.binary} ({installed})'])
        self.assertEqual(self.asked(), 1)

    # spectra-scenario: safari-browser-release-check / There is a newer release / behind the checkout as well
    def test_checkout_is_still_compared(self):
        self.make_checkout(['code', 'code'])
        self.install('v1.0.0')
        self.release('v1.1.0')
        out = self.run_hook()
        self.assertIn('1 commit touching the compiled code', out)
        self.assertEqual(len(self.hint(out)), 1)

    # spectra-scenario: safari-browser-release-check / The hook asks once a day / second session
    def test_once_a_day(self):
        self.gnu_tools_first()
        self.release('v2.8.0')
        self.install('v2.7.0')
        first = self.run_hook()
        self.release('v2.9.0')
        self.assertEqual(self.run_hook(), first)
        self.assertEqual(self.network_calls(),
                         'curl -sIL --max-time 3 https://github.com/PsychQuant/safari-browser/releases/latest\n')
        hour = 3600
        for age, asked, version in ((23 * hour, 1, 'v2.8.0'), (25 * hour, 2, 'v2.9.0'), (-hour, 3, 'v2.9.0')):    # -hour: from the future
            with self.subTest(age=age):
                stamp = time.time() - age
                os.utime(self.cache, (stamp, stamp))
                self.assertIn(f'safari-browser {version} available', self.run_hook())
                self.assertEqual(self.asked(), asked)

    # spectra-scenario: safari-browser-release-check / The question gets no answer / no usable answer
    def test_no_usable_answer(self):
        self.install('v2.7.0')
        quiet = [f'✓ safari-browser installed: {self.binary} (v2.7.0)']
        for answer in (None, '', 'HTTP/2 429 \r\n\r\n', '<html>Log in to this network</html>',
                       'HTTP/2 302 \r\nlocation: https://login.example/portal\r\n\r\n',
                       'HTTP/2 302 \r\nlocation: https://other.example/a/b/releases/tag/v9.9.9\r\n\r\n',
                       'HTTP/2 302 \r\nlocation: https://github.com/PsychQuant/safari-browser/releases/tag/v3;id\r\n\r\n'):
            with self.subTest(answer=answer):
                shutil.rmtree(self.cache.parent, ignore_errors=True)
                self.network_log.unlink(missing_ok=True)
                self.answer.unlink(missing_ok=True) if answer is None else self.answer.write_text(answer)
                self.assertEqual(self.run_hook().splitlines(), quiet)
                self.assertEqual(self.stderr, '')
                self.assertEqual(self.run_hook().splitlines(), quiet)
                self.assertEqual(self.asked(), 1)           # a day without an answer is a day all the same

    # spectra-scenario: safari-browser-release-check / The question gets no answer / an earlier answer
    def test_earlier_answer_is_kept(self):
        self.install('v2.7.0')
        self.cache.parent.mkdir(parents=True)
        self.cache.write_text('2.8.0\n')
        os.utime(self.cache, (T0, T0))
        self.assertIn('safari-browser v2.8.0 available', self.run_hook())
        self.assertEqual((self.asked(), self.cache.read_text()), (1, '2.8.0\n'))
        self.cache.write_text('$(id)\n')                    # not a version
        self.assertEqual(self.hint(self.run_hook()), [])

    # spectra-scenario: safari-browser-release-check / The question gets no answer / a server that does not answer
    def test_server_that_does_not_answer(self):
        self.install('v2.7.0')
        with socket.create_server(('127.0.0.1', 0)) as server:      # takes the connection and says nothing
            address = 'http://127.0.0.1:%d/' % server.getsockname()[1]
            self.write_executable(self.shims / 'curl', '#!/bin/bash\nexec /usr/bin/curl --noproxy "*" '
                                  f'"${{@/https:\\/\\/github.com\\//{address}}}"\n')
            self.assertEqual(self.hint(self.run_hook()), [])
            server.settimeout(5)
            server.accept()[0].close()                      # it was really asked
        self.assertGreaterEqual(self.elapsed, 3)
        self.assertLess(self.elapsed, BOUND)

    # spectra-scenario: safari-browser-release-check / The version cannot be compared / no release number
    def test_version_that_cannot_be_compared(self):
        self.release('v2.9.0')
        for installed in ('unsupported', 'unknown', '0123abc', 'v2.9', 'v2.7.0-beta'):
            with self.subTest(installed=installed):
                self.install(installed)
                self.assertEqual(len(self.run_hook().splitlines()), 1)
                self.assertEqual(self.asked(), 0)

    # spectra-scenario: safari-browser-release-check / The hook asks once a day / no place for the note
    def test_no_place_for_the_note(self):
        self.release('v2.9.0')
        self.install('v2.7.0')
        (self.home / '.cache').write_text('a file\n')
        self.assertEqual(self.run_hook().splitlines(), [f'✓ safari-browser installed: {self.binary} (v2.7.0)'])
        self.assertEqual((self.asked(), self.stderr), (0, ''))


class NothingReplaced(CheckCliTestCase):
    def test_not_installed_asks_nothing(self):
        self.run_hook()
        self.assertEqual(self.network_calls(), '')

    def test_the_installed_binary_is_never_replaced(self):
        # both verdict paths: behind by commits, and older by file time
        hashes = self.make_checkout(CODE_DOCS_CODE_DOCS_CODE)
        for behavior, age in ((f'v1.0.0-0-g{hashes[0][:7]}', None), ('unsupported', 1)):
            with self.subTest(behavior=behavior):
                self.install(behavior, age_days=age)
                before = self.binary.read_bytes()
                out = self.run_hook()
                self.assertIn('⬆️', out)                                    # the stale path ran
                self.assertEqual(self.binary.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
