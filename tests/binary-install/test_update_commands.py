#!/usr/bin/env python3
"""The install and update commands of the SessionStart hooks (#171).

Each test runs a hook in a temporary HOME. `curl`, `claude`, `security`, `swift` and `timeout` are stand-ins that come
first in PATH, so nothing is downloaded and the real ~/bin is never read or written. The commands the hooks print are
then executed, because the defect was in what they do and not in how they look.

Run: python3 tests/binary-install/test_update_commands.py
"""
import hashlib
import itertools
import json
import os
import random
import re
import shutil
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

PLUGINS = Path(__file__).resolve().parents[2] / 'plugins'
# plugin -> (hook, asset)
HOOKS = {
    'che-apple-notes-mcp': ('hooks/check-mcp.sh', 'CheAppleNotesMCP'),
    'che-duckdb-mcp': ('hooks/check-duckdb.sh', 'CheDuckDBMCP'),
    'che-things-mcp': ('hooks/check-mcp.sh', 'CheThingsMCP'),
    'che-zotero-mcp': ('hooks/check-zotero.sh', 'CheZoteroMCP'),
    'gifthub': ('hooks/session-start.sh', 'gfh'),
}
FIRST_INSTALL = ('che-apple-notes-mcp', 'che-things-mcp')      # print or run a first install, and have a wrapper
# Where a network that wants a login can send the question about the latest release: addresses that end like a release
OTHER_SITES = ('https://login.example/New/repo/releases/tag/', 'https://github.com.login.example/New/repo/releases/tag/',
               'https://login.example/?from=https://github.com/New/repo/releases/tag/', 'http://github.com/New/repo/releases/tag/')
SHELLS = [s for s in (['/bin/bash', '-c'], ['/bin/zsh', '-f', '-c']) if os.path.exists(s[0])]

FAKE_CURL = r'''#!/usr/bin/env python3
import json, os, re, sys, time
c = json.load(open(os.environ['FAKE_CURL_CONFIG']))
args, urls, out, limit, connect = sys.argv[1:], [], None, 0, 0
flags = ''.join(a[1:] for a in args if re.fullmatch(r'-[A-Za-z]+', a))
i = 0
while i < len(args):
    if args[i] == '-o': out = args[i + 1]; i += 1
    elif args[i] == '--max-time': limit = float(args[i + 1]); i += 1
    elif args[i] == '--connect-timeout': connect = float(args[i + 1]); i += 1
    elif args[i] in ('-w', '--retry'): i += 1
    elif not args[i].startswith('-'): urls.append(args[i])     # every address, whatever its protocol
    i += 1
url = urls[0] if urls else ''
open(c['log'], 'a').write(''.join(u + '\n' for u in urls))
open(c['log'] + '.limits', 'a').write('%g %s %g\n' % (limit, url, connect))
def status_line(status):
    if '-w' in args: sys.stdout.write(args[args.index('-w') + 1].replace('\\n', '\n').replace('%{http_code}', status))
    sys.stdout.flush()
def fail(code, text, status='000'):
    if 'S' in flags or 's' not in flags: sys.stderr.write(text + '\n')
    status_line(status)
    sys.exit(code)
def send(data, status=200):
    if out: open(out, 'wb').write(data)      # like curl: an existing file keeps its inode
    else: sys.stdout.buffer.write(data)
    status_line(str(status))
def refuse(status):
    if 'f' in flags:
        fail(22, 'curl: (22) The requested URL returned error: %d' % status)
    send(b'an error page', status)
if c['mode'] == 'page':                       # a network that answers every request itself
    if 'I' in flags: print('HTTP/2 200\r\ncontent-type: text/html\r\n\r')
    else: send(c['page'].encode())
    sys.exit()
if c['mode'] == 'offline': fail(6, 'curl: (6) Could not resolve host: github.com')
if c['mode'] == 'untrusted': fail(60, 'curl: (60) SSL certificate problem\nMore details here: https://curl.se/docs/\n\nTo learn more')
tag = c['tag']
if url.endswith('/releases/latest'):
    if c['lookup'] == 'error': fail(22, 'curl: (22) The requested URL returned error: 403')
    if c['lookup'] == 'slow' and 0 < limit < 7: fail(28, 'curl: (28) Operation timed out')   # answers after 7 seconds
if 'I' in flags and url.endswith('/releases/latest'):
    hops = ['https://github.com/New/repo/releases/latest'] if c['transferred'] else []
    hops.append(c['tag_page'] + tag)
    for h in hops if 'L' in flags else hops[:1]: print('HTTP/2 301\r\nlocation: ' + h + '\r\n\r')
elif 'L' not in flags: send(b'', 302)          # GitHub answers with a redirect before the file
elif url.endswith('.sha256'):
    if c['sha_file'] is None: fail(22, 'curl: (22) The requested URL returned error: 404')
    send((c['sha_file'] + '\n').encode())
elif '/releases/expanded_assets/' in url:
    if c['page'] is None: fail(22, 'curl: (22) The requested URL returned error: 404')
    send(c['page'].encode())
elif c['other_session']:                      # which finishes its install during this download
    open(c['other_session'], 'wb').write(open(c['asset'], 'rb').read())
    os.chmod(c['other_session'], 0o755)
    fail(18, 'curl: (18) end of response with bytes missing', '200')
elif c['mode'] in ('403', '404', '429', '500'): refuse(int(c['mode']))
elif any('/releases/download/%s/' % t in url for t in (tag, c['older'])) or '/releases/latest/download/' in url:
    data = open(c['asset'], 'rb').read()
    if c['mode'] == 'cut':
        open(out, 'wb').write(data[:len(data) // 3])
        fail(18, 'curl: (18) end of response with bytes missing', '200')     # the status came before the transfer stopped
    if c['mode'] == 'stall':
        send(data[:len(data) // 3]); time.sleep(30)
    send(data)
elif '/releases/download/' in url: refuse(404)
else: fail(22, 'curl: (22) unexpected URL ' + url)
'''


def program(version):
    """A stand-in for a server: prints its version. Cut to a third it prints nothing."""
    return ('#!/bin/sh\n' + '# padding\n' * 200 + 'echo %s\n' % version).encode()


def page(entries, tag='v2.0.0'):
    """The part of releases/expanded_assets that matters: each asset's link, then its digest when it has one."""
    out = []
    for name, digest in entries:
        out.append('<a href="/New/repo/releases/download/%s/%s" rel="nofollow">' % (tag, name))
        if digest:
            out.append('<span class="Truncate-text">sha256:%s</span>\n<clipboard-copy value="sha256:%s">'
                       % (digest, digest))
    return '\n'.join(out) + '\n'


def named_release(plugin):
    """The version of the binary that the wrapper of a plugin names in its own text."""
    script, = (PLUGINS / plugin / 'bin').glob('*-wrapper.sh')
    return re.search(r'^DESIRED_VERSION="(.*)"$', script.read_text(), re.M).group(1)


class Case(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.home = self.root / 'a home'
        self.cwd = self.root / 'work'
        self.tools = self.root / 'tools'
        for d in (self.home, self.cwd, self.tools):
            d.mkdir()
        (self.cwd / '.gfh.json').write_text('{}')
        self.release = self.root / 'release'
        self.release.write_bytes(program('2.0.0'))
        self.sha = hashlib.sha256(program('2.0.0')).hexdigest()
        self.log = self.root / 'curl.log'
        self.log.touch()
        self.tool('curl', FAKE_CURL)
        self.tool('timeout', '#!/bin/sh\nshift 3; exec "$@"\n')      # timeout -s KILL 2 …
        self.tool('claude', '#!/bin/sh\nexit 1\n')
        self.tool('security', '#!/bin/sh\nexit 0\n')
        self.serve()

    def tool(self, name, text):
        path = self.tools / name
        path.write_text(text)
        path.chmod(0o755)

    def serve(self, mode='ok', sha_file='default', page=None, transferred=False, lookup='ok', tag='v2.0.0',
              other_session=None, older=None, tag_page='https://github.com/New/repo/releases/tag/'):
        if sha_file == 'default':
            sha_file = self.sha
        (self.root / 'curl.json').write_text(json.dumps({
            'log': str(self.log), 'tag': tag, 'asset': str(self.release), 'mode': mode,
            'sha_file': sha_file, 'page': page, 'transferred': transferred,
            'lookup': lookup, 'other_session': other_session, 'older': older, 'tag_page': tag_page}))

    def limits(self):
        """One line for each request: --max-time, URL, --connect-timeout."""
        return Path(str(self.log) + '.limits')

    def environment(self):
        return {'HOME': str(self.home), 'PATH': '%s:/usr/bin:/bin:/usr/sbin:/sbin' % self.tools,
                'FAKE_CURL_CONFIG': str(self.root / 'curl.json'), 'LC_ALL': 'en_US.UTF-8', 'TMPDIR': str(self.root)}

    def plugin(self, name):
        """A copy of the scripts of a plugin that looks into an empty directory instead of the /usr/local/bin of this
        machine."""
        root = self.root / 'plugins' / name
        if not root.exists():
            for part in ('.claude-plugin', 'bin', 'hooks'):
                if (PLUGINS / name / part).is_dir():
                    shutil.copytree(PLUGINS / name / part, root / part)
            for script in root.rglob('*.sh'):
                script.write_text(script.read_text().replace('/usr/local/bin', str(self.root / 'usr-local-bin')))
        return root

    def run_(self, argv, **kw):
        # errors='replace': whoever reads the output as text sees invalid UTF-8 this way
        p = subprocess.run(argv, cwd=self.cwd, env=self.environment(), stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, encoding='utf-8', errors='replace', timeout=60, **kw)
        return p.returncode, p.stdout

    def hook(self, plugin):
        return self.run_(['/bin/bash', str(self.plugin(plugin) / HOOKS[plugin][0])],
                         input='{"hook_event_name": "SessionStart"}\n')[1]

    def installed(self, plugin):
        return self.home / 'bin' / HOOKS[plugin][1]

    def install_old(self, plugin, content=program('1.0.0')):
        path = self.installed(plugin)
        shutil.rmtree(path.parent, ignore_errors=True)
        path.parent.mkdir()
        path.write_bytes(content)
        path.chmod(0o755)
        return path

    def command(self, output):
        lines = [l for l in output.splitlines() if 'curl -sSL' in l]
        self.assertEqual(len(lines), 1, output)
        return re.sub(r'^.*?(Update|Install): ', '', lines[0]).strip()

    def version_of(self, path):
        return subprocess.run([str(path)], stdout=subprocess.PIPE, text=True).stdout.strip()

    def assert_only_file(self, path):
        self.assertEqual([p.name for p in path.parent.iterdir()], [path.name])

    def assert_untouched(self, path, inode):
        self.assertEqual(self.version_of(path), '1.0.0')
        self.assertEqual(path.stat().st_ino, inode)
        self.assert_only_file(path)

    def each_update(self, check):
        """Run every hook's update command in every shell; check(path, inode before, exit status, output)."""
        for plugin in HOOKS:
            for shell in SHELLS:
                with self.subTest(plugin=plugin, shell=shell[0]):
                    path = self.install_old(plugin)
                    inode = path.stat().st_ino
                    # held open: a file system can hand a freed inode number to the next file
                    with open(path, 'rb'):
                        rc, out = self.run_(shell + [self.command(self.hook(plugin))])
                        check(path, inode, rc, out)


class PrintedCommands(Case):
    # spectra-scenario: plugin-binary-install / The printed command is run while an older version is installed / update replaces the inode
    def test_update_replaces_the_inode(self):
        def check(path, inode, rc, out):
            self.assertEqual(rc, 0, out)
            self.assertEqual(self.version_of(path), '2.0.0')
            self.assertNotEqual(path.stat().st_ino, inode)
            self.assertEqual(path.stat().st_mode & 0o777, 0o755)
            self.assert_only_file(path)
        self.each_update(check)

    # spectra-scenario: plugin-binary-install / The printed command is run while an older version is installed / shell with aliases
    def test_shell_with_aliases(self):
        self.tool('refuse', '#!/bin/sh\necho "refuse: unknown option" >&2\nexit 1\n')
        for shell, setup in ((['/bin/bash', '-c'], 'shopt -s expand_aliases'), (['/bin/zsh', '-f', '-c'], 'setopt aliases')):
            if not os.path.exists(shell[0]):
                continue
            for mode in ('ok', 'page'):
                with self.subTest(shell=shell[0], mode=mode):
                    self.serve(sha_file=None)
                    path = self.install_old('gifthub')
                    inode = path.stat().st_ino
                    command = self.command(self.hook('gifthub'))
                    self.serve(mode=mode, sha_file=None, page='<html>log in</html>')
                    # an alias counts from the next line that the shell reads
                    rc, out = self.run_(shell + ['%s\nalias rm=refuse grep=refuse\neval "$1"' % setup, 'x', command])
                    if mode == 'ok':
                        self.assertEqual((rc, self.version_of(path)), (0, '2.0.0'), out)
                        self.assert_only_file(path)
                    else:
                        self.assertNotEqual(rc, 0, out)
                        self.assertIn('not a program', out)
                        self.assert_untouched(path, inode)

    # spectra-scenario: plugin-binary-install / The binary is not installed / first install into a missing directory
    def test_first_install_into_a_missing_directory(self):
        for plugin in ('che-apple-notes-mcp', 'gifthub'):
            for shell in SHELLS:
                with self.subTest(plugin=plugin, shell=shell[0]):
                    shutil.rmtree(self.home / 'bin', ignore_errors=True)
                    if plugin in FIRST_INSTALL:
                        self.serve(tag='v' + named_release(plugin))
                    rc, out = self.run_(shell + [self.command(self.hook(plugin))])
                    self.assertEqual(rc, 0, out)
                    self.assertEqual(self.version_of(self.installed(plugin)), '2.0.0')

    # spectra-scenario: plugin-binary-install / The binary was found outside the directory of the wrapper / duckdb found in a second directory
    def test_duckdb_found_in_a_second_directory(self):
        path = self.install_old('che-duckdb-mcp')
        (self.home / '.local').mkdir()
        path.parent.rename(self.home / '.local' / 'bin')
        rc, out = self.run_(SHELLS[0] + ['umask 077; ' + self.command(self.hook('che-duckdb-mcp'))])
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.version_of(path), '2.0.0')
        self.assertEqual(path.stat().st_mode & 0o777, 0o755)

    # spectra-scenario: plugin-binary-install / The checksum does not match / wrong content is refused
    def test_wrong_content_is_refused(self):
        self.serve(sha_file='0' * 64 + '  asset')
        def check(path, inode, rc, out):
            self.assertNotEqual(rc, 0, out)
            self.assertIn('FAILED', out)
            self.assert_untouched(path, inode)
        self.each_update(check)

    # spectra-scenario: plugin-binary-install / The checksum is only on the release page / digest from the release page
    def test_digest_from_the_release_page(self):
        for plugin, (_, asset) in HOOKS.items():
            with self.subTest(plugin=plugin):
                self.install_old(plugin)
                self.serve(sha_file=None, page=page([(asset + '.mcpb', 'a' * 64), (asset, self.sha)]))
                said = self.hook(plugin)
                command = self.command(said)
                self.assertIn(self.sha, command)
                self.assertNotIn('a' * 64, command)
                self.assertNotIn('not checked', said)
                self.assertIn('/releases/download/v2.0.0/' + asset, command)

    # spectra-scenario: plugin-binary-install / No checksum is published / unchecked download is announced
    def test_unchecked_download_is_announced(self):
        for plugin, (_, asset) in HOOKS.items():
            for entries in ([('other', 'a' * 64)], [(asset, None), ('other', 'a' * 64)]):
                with self.subTest(plugin=plugin, entries=entries):
                    path = self.install_old(plugin)
                    self.serve(sha_file=None, page=page(entries))
                    said = self.hook(plugin)
                    self.assertIn('not checked', said)
                    rc, out = self.run_(SHELLS[0] + [self.command(said)])
                    self.assertEqual(rc, 0, out)
                    self.assertEqual(self.version_of(path), '2.0.0')

    # spectra-scenario: plugin-binary-install / The release file is not available / download answers 404
    def test_download_answers_404(self):
        self.serve(mode='404')
        def check(path, inode, rc, out):
            self.assertNotEqual(rc, 0, out)
            self.assertIn('the download failed: HTTP 404', out)
            self.assert_untouched(path, inode)
        self.each_update(check)

    # spectra-scenario: plugin-binary-install / A page comes in place of an unchecked download / page for a printed command
    def test_page_for_a_printed_command(self):
        for text in ('<!DOCTYPE html>\n<html>log in</html>\n', ' ca fe ba be', ' #!/bin/sh\n', ''):
            def check(plugin, shell):
                path = self.install_old(plugin)
                inode = path.stat().st_ino
                self.serve(sha_file=None)
                command = self.command(self.hook(plugin))
                self.serve(mode='page', page=text)
                rc, out = self.run_(shell + [command])
                self.assertNotEqual(rc, 0, out)
                self.assertIn('the download is not a program', out)
                self.assert_untouched(path, inode)
            for plugin in HOOKS:
                for shell in SHELLS:
                    with self.subTest(text=text, plugin=plugin, shell=shell[0]):
                        check(plugin, shell)

    # spectra-scenario: plugin-binary-install / A page comes in place of an unchecked download / both kinds of Mach-O file from a printed command
    def test_both_kinds_of_mach_o_file_from_a_printed_command(self):
        for magic in ('cafebabe', 'cffaedfe'):              # for several processors, and for one
            data = bytes.fromhex(magic) + bytes(60)         # enough for the check, but it does not run
            self.release.write_bytes(data)
            self.serve(sha_file=None)
            for plugin in HOOKS:
                for shell in SHELLS:
                    with self.subTest(magic=magic, plugin=plugin, shell=shell[0]):
                        path = self.install_old(plugin)
                        rc, out = self.run_(shell + [self.command(self.hook(plugin))])
                        self.assertEqual((rc, path.read_bytes()), (0, data), out)

    # spectra-scenario: plugin-binary-install / The transfer stops part-way / download is cut off
    def test_download_is_cut_off(self):
        def check(path, inode, rc, out):
            self.assertNotEqual(rc, 0, out)
            self.assertIn('curl: (18)', out)
            self.assert_untouched(path, inode)
        for sha_file in (self.sha, None):           # without a checksum only the exit status of curl tells it
            with self.subTest(sha_file=sha_file):
                self.serve(mode='cut', sha_file=sha_file)
                self.each_update(check)

    # spectra-scenario: plugin-binary-install / The path has characters outside ASCII / home directory with a Chinese name
    def test_home_directory_with_a_chinese_name(self):
        self.home = self.root / '王小明 家'
        self.home.mkdir()
        for plugin in HOOKS:
            for shell in SHELLS:
                with self.subTest(plugin=plugin, shell=shell[0]):
                    path = self.install_old(plugin)
                    command = self.command(self.hook(plugin))
                    self.assertTrue(command.isascii(), command)
                    rc, out = self.run_(shell + [command])
                    self.assertEqual(rc, 0, out)
                    self.assertEqual(self.version_of(path), '2.0.0')

    # spectra-scenario: plugin-binary-install / The path has characters outside ASCII / random home directories
    def test_random_home_directories(self):
        seed, count = 171, 30
        draw = random.Random(seed)
        for i in range(count):
            name = 'h' + ''.join(draw.choice('ab7 \'"$`;&*\\()!#~éü王小明澈鄭家😀') for _ in range(draw.randint(1, 12)))
            plugin, shell = list(HOOKS)[i % len(HOOKS)], SHELLS[i % len(SHELLS)]
            with self.subTest(seed=seed, i=i, name=name, plugin=plugin, shell=shell[0]):
                self.home = self.root / str(i) / name
                self.home.mkdir(parents=True)
                path = self.install_old(plugin)
                command = self.command(self.hook(plugin))
                self.assertTrue(command.isascii(), command)
                rc, out = self.run_(shell + [command])
                self.assertEqual(rc, 0, out)
                self.assertEqual(self.version_of(path), '2.0.0')
                self.assert_only_file(path)
                # the python3 of the stand-ins creates Library in an empty home directory
                self.assertEqual({p.name for p in self.home.iterdir()} - {'Library'}, {'bin'})
                self.assertEqual([p.name for p in self.home.parent.iterdir()], [name])
                self.assertEqual([p.name for p in self.cwd.iterdir()], ['.gfh.json'])

    # spectra-scenario: plugin-binary-install / The latest version is unknown / version lookup fails before a first install
    def test_version_lookup_fails_before_a_first_install(self):
        self.serve(lookup='error')
        for plugin in ('che-apple-notes-mcp', 'gifthub'):
            with self.subTest(plugin=plugin):
                shutil.rmtree(self.home / 'bin', ignore_errors=True)
                if plugin in FIRST_INSTALL:         # its hook takes the version from the wrapper, not from a lookup
                    shutil.rmtree(self.plugin(plugin) / 'bin')
                said = self.hook(plugin)
                self.assertIn('/releases/latest/download/', self.command(said))
                self.assertNotIn(self.sha, said)
                self.assertIn('not checked', said)
                rc, out = self.run_(SHELLS[0] + [self.command(said)])
                self.assertEqual(rc, 0, out)
                self.assertEqual(self.version_of(self.installed(plugin)), '2.0.0')
                self.assert_only_file(self.installed(plugin))

    @staticmethod
    def default_signals():
        # a child inherits ignored signals: SIGINT from a background job, SIGHUP from nohup
        for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, signal.SIG_DFL)

    # spectra-scenario: plugin-binary-install / The user interrupts the download / signal during the download
    def test_signal_during_the_download(self):
        self.serve(mode='stall')
        path = self.install_old('gifthub')
        command = self.command(self.hook('gifthub'))
        for shell in SHELLS:
            for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
                with self.subTest(shell=shell[0], signal=sig.name):
                    path = self.install_old('gifthub')
                    inode = path.stat().st_ino
                    # a process group of its own: the signal reaches this command and its curl, nothing else
                    p = subprocess.Popen(shell + [command], cwd=self.cwd, env=self.environment(),
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                                         preexec_fn=self.default_signals)
                    end = time.time() + 20
                    while time.time() < end and not any(f != path and f.stat().st_size for f in path.parent.iterdir()):
                        time.sleep(0.05)
                    self.assertEqual(len(list(path.parent.iterdir())), 2, 'the download did not start')
                    os.killpg(p.pid, sig)
                    self.assertNotEqual(p.wait(timeout=20), 0)
                    # the outer shell can end before its subshell has removed the file
                    while time.time() < end and len(list(path.parent.iterdir())) > 1:
                        time.sleep(0.05)
                    self.assert_untouched(path, inode)


class OtherInstalls(Case):
    # spectra-scenario: plugin-binary-install / Automatic install of che-things-mcp / automatic install succeeds and fails visibly
    def test_automatic_install_of_things(self):
        path = self.installed('che-things-mcp')
        self.serve(mode='404')
        hook = ['/bin/bash', str(self.plugin('che-things-mcp') / HOOKS['che-things-mcp'][0])]
        p = subprocess.run(hook, cwd=self.cwd, env=self.environment(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding='utf-8')
        # Claude Code passes on what a SessionStart hook prints on stdout, and only when it ends with status 0
        self.assertEqual((p.returncode, p.stderr), (0, ''))
        self.assertIn('HTTP 404', p.stdout)
        self.assertIn('❌', p.stdout)
        self.assertEqual(list(path.parent.iterdir()), [])
        self.serve(tag='v' + named_release('che-things-mcp'))
        said = self.hook('che-things-mcp')
        self.assertIn('✅ Installed', said)
        self.assertNotIn('OK', said)
        self.assertEqual(self.version_of(path), '2.0.0')

    # spectra-scenario: plugin-binary-install / Automatic install of che-things-mcp / automatic install on a network with a login page
    def test_automatic_install_on_a_network_with_a_login_page(self):
        self.serve(mode='page', page='<html>log in</html>')
        said = self.hook('che-things-mcp')
        self.assertIn('❌', said)
        self.assertIn('not a program', said)
        self.assertEqual(list(self.installed('che-things-mcp').parent.iterdir()), [])

    # spectra-scenario: plugin-binary-install / Automatic install of che-things-mcp / registration succeeds or fails
    def test_registration_succeeds_or_fails(self):
        self.serve(tag='v' + named_release('che-things-mcp'))
        for script, shown in (('exit 0', '✅ Registered with Claude Code'),
                              ('echo "File modified: settings"; exit 0', 'File modified: settings'),
                              ('echo "Invalid scope: user" >&2; exit 1', 'Invalid scope: user'),
                              ('echo "cannot write the settings"; exit 3', 'cannot write the settings'),
                              ('exit 4', 'claude ended with status 4')):
            with self.subTest(script=script):
                shutil.rmtree(self.home / 'bin', ignore_errors=True)
                (self.home / 'asked').unlink(missing_ok=True)
                self.tool('claude', '#!/bin/sh\n[ "$2" = add ] || exit 0\necho "$@" >"$HOME/asked"\n%s\n' % script)
                rc, said = self.run_(['/bin/bash', str(self.plugin('che-things-mcp') / HOOKS['che-things-mcp'][0])])
                self.assertEqual(rc, 0, said)
                self.assertIn('✅ Installed', said)
                self.assertIn(shown, said)
                self.assertEqual((self.home / 'asked').read_text().strip(),
                                 'mcp add --scope user che-things-mcp -- %s' % self.installed('che-things-mcp'))
                failed = not script.endswith('exit 0')
                self.assertEqual('✅ Registered' in said, not failed, said)
                self.assertEqual('not registered with Claude Code' in said, failed, said)
                by_hand = [l for l in said.splitlines() if 'Register: ' in l]
                self.assertEqual(len(by_hand), failed, said)
                if failed:                      # the command it prints asks claude for the same
                    (self.home / 'asked').unlink()
                    self.run_(['/bin/zsh', '-f', '-c', by_hand[0].split('Register: ')[1]])
                    self.assertEqual((self.home / 'asked').read_text().strip(),
                                     'mcp add --scope user che-things-mcp -- %s' % self.installed('che-things-mcp'))

    # spectra-scenario: plugin-binary-install / Development install of gfh / development install replaces the inode
    def test_development_install_of_gfh(self):
        path = self.install_old('gifthub')
        inode = path.stat().st_ino
        (self.cwd / 'Package.swift').write_text('name: "GiftHub"')
        build = self.cwd / '.build' / 'release'
        build.mkdir(parents=True)
        (build / 'gfh').write_bytes(program('2.0.0'))
        (build / 'gfh').chmod(0o755)
        self.tool('swift', '#!/bin/sh\nexit 0\n')
        event = json.dumps({'tool_input': {'command': 'swift build'}, 'tool_response': 'Build complete!'})
        hook = ['/bin/bash', str(PLUGINS / 'gifthub/hooks/auto-install.sh')]
        with open(path, 'rb'):
            out = self.run_(hook, input=event)[1]
            self.assertIn('auto-installed', out)
            self.assertEqual(self.version_of(path), '2.0.0')
            self.assertNotEqual(path.stat().st_ino, inode)
            self.assertEqual(path.stat().st_mode & 0o777, 0o755)
        self.assert_only_file(path)
        (build / 'gfh').unlink()
        out = self.run_(hook, input=event)[1]
        self.assertNotIn('auto-installed to', out)
        self.assertIn('failed', out)
        self.assertEqual(self.version_of(path), '2.0.0')
        self.assert_only_file(path)


class Hooks(Case):
    # spectra-scenario: plugin-binary-install / One copy is changed alone / five identical copies
    def test_five_identical_copies(self):
        for name, plugins in (('latest_version', HOOKS), ('is_newer', HOOKS), ('set_release_command', HOOKS),
                              ('version_answer', HOOKS), ('set_first_install_command', FIRST_INSTALL)):
            copies = {}
            for plugin in plugins:
                hook = HOOKS[plugin][0]
                found = re.findall(r'^%s\(\) \{\n.*?^\}\n' % name, (PLUGINS / plugin / hook).read_text(), re.M | re.S)
                self.assertEqual(len(found), 1, plugin)
                copies[plugin] = found[0]
            self.assertEqual(len(set(copies.values())), 1, name + ' differs between the hooks')

    # spectra-scenario: plugin-binary-install / The latest release is older than the installed version / installed version is newer
    def test_installed_version_is_newer(self):
        for installed, latest, newer in (('0.4.0', '0.3.0', False), ('2.10.0', '2.9.0', False), ('2.0.0', '2.0.0', False),
                                         ('2.9.0', '2.10.0', True)):
            self.serve(tag='v' + latest)
            for plugin in HOOKS:
                with self.subTest(plugin=plugin, installed=installed, latest=latest):
                    self.install_old(plugin, program(installed))
                    said = self.hook(plugin)
                    if newer:
                        self.assertIn(' → v%s available' % latest, said)
                        self.assertIn('/releases/download/v2.10.0/', self.command(said))
                    else:
                        self.assert_no_update(plugin, installed)
                        self.assertEqual(installed == latest and plugin in ('che-apple-notes-mcp', 'che-things-mcp'),
                                         '(latest)' in said)

    # spectra-scenario: plugin-binary-install / The latest release is older than the installed version / answer with two versions
    def test_answer_with_two_versions(self):
        for plugin in HOOKS:
            with self.subTest(plugin=plugin):
                asked = 'version' if plugin == 'gifthub' else '--version'
                self.install_old(plugin, ('#!/bin/sh\n[ "$*" = %s ] && echo "program v1.9.9 (built with swift 6.2.1)"\n'
                                          % asked).encode())
                self.assertRegex(self.hook(plugin), r'1\.9\.9 → v2\.0\.0 available')

    def without_timeout(self):
        """The tools of this system without `timeout`, as on macOS 26 and before."""
        (self.tools / 'timeout').unlink()
        for system in ('/usr/bin', '/bin', '/usr/sbin', '/sbin'):
            for path in os.listdir(system):
                if path != 'timeout' and not (self.tools / path).exists():
                    (self.tools / path).symlink_to(os.path.join(system, path))
        self.environment = lambda: dict(Case.environment(self), PATH=str(self.tools))
        self.assertNotEqual(self.run_(['/bin/bash', '-c', 'command -v timeout'])[0], 0)

    # spectra-scenario: plugin-binary-install / The system has no timeout command / update without timeout
    def test_update_without_timeout(self):
        self.without_timeout()
        for plugin in HOOKS:
            with self.subTest(plugin=plugin):
                path = self.install_old(plugin)
                said = self.hook(plugin)
                self.assertRegex(said, r'1\.0\.0 → v2\.0\.0 available')
                self.assertEqual(self.run_(SHELLS[0] + [self.command(said)])[0], 0)
                self.assertEqual(self.version_of(path), '2.0.0')

    def with_and_without_timeout(self):
        """Yields True with the real `timeout` of this system, that of macOS first, and then False without any."""
        (self.tools / 'timeout').unlink()
        real = shutil.which('timeout', path='/usr/bin:/bin:' + os.environ['PATH'])
        if real:
            (self.tools / 'timeout').symlink_to(real)
            yield True
        else:
            with self.subTest(has_timeout=True):
                self.skipTest('not tested: this system has no timeout command')
            self.tool('timeout', '')
        self.without_timeout()
        yield False

    # spectra-scenario: plugin-binary-install / The installed program does not end / program that does not end
    def test_program_that_does_not_end(self):
        for has_timeout in self.with_and_without_timeout():
            for plugin in HOOKS:
                for ignored in ('', 'trap "" TERM\n'):
                    with self.subTest(plugin=plugin, has_timeout=has_timeout, ignored=ignored):
                        self.install_old(plugin, ('#!/bin/sh\n%sexec sleep 40\n' % ignored).encode())
                        start = time.time()
                        said = self.hook(plugin)
                        self.assertLess(time.time() - start, 30)
                        self.assertEqual('gfh may be broken' in said, plugin == 'gifthub', said)
                        self.assertEqual('curl' in said, plugin == 'gifthub', said)
                        for message in ('Alarm clock', 'Killed', 'Terminated'):
                            self.assertNotIn(message, said)

    # spectra-scenario: plugin-binary-install / The installed program does not end / child process and ignored signals
    def test_child_process_and_ignored_signals(self):
        for has_timeout in self.with_and_without_timeout():
            for plugin in HOOKS:
                for alarm, term in itertools.product((signal.SIG_DFL, signal.SIG_IGN), ('', 'trap "" TERM; ')):
                    with self.subTest(plugin=plugin, has_timeout=has_timeout, alarm=alarm, term=term):
                        self.install_old(plugin, ('#!/bin/sh\n(%sexec sleep 40) &\necho $! >"$HOME/child"\nwait\n' % term).encode())
                        number = self.home / 'child'
                        for _ in range(3):              # on a busy machine the program can start after its deadline
                            number.unlink(missing_ok=True)      # that of the check before (#202)
                            start = time.time()
                            self.run_(['/bin/bash', str(self.plugin(plugin) / HOOKS[plugin][0])], input='',
                                      preexec_fn=lambda: signal.signal(signal.SIGALRM, alarm))
                            self.assertLess(time.time() - start, 30)
                            child = number.read_text().strip() if number.exists() else ''
                            if child:
                                break
                        self.assertTrue(child, 'the hook did not start the installed program')
                        self.assertNotEqual(subprocess.run(['/bin/ps', '-p', child], stdout=subprocess.DEVNULL).returncode, 0,
                                            'the child process still runs')

    # spectra-scenario: plugin-binary-install / The installed program does not report a version / nothing on standard input
    def test_nothing_on_standard_input(self):
        for plugin in ('che-zotero-mcp', 'gifthub'):
            with self.subTest(plugin=plugin):
                self.install_old(plugin, b'#!/bin/sh\ncat >"$HOME/asked"\necho 2.0.0\n')
                self.hook(plugin)
                self.assertEqual((self.home / 'asked').read_text(), '')
                (self.home / 'asked').unlink()

    # spectra-scenario: plugin-binary-install / The installed program does not report a version / server that answers with an error
    def test_server_that_answers_with_an_error(self):
        answer = '#!/bin/sh\ncat >/dev/null\necho \'{"error":{"code":-32700},"jsonrpc":"2.0"}\'\n'
        for plugin in HOOKS:
            if plugin == 'gifthub':
                continue
            with self.subTest(plugin=plugin):
                self.install_old(plugin, answer.encode())
                said = self.hook(plugin)
                self.assertNotIn('curl', said)
                self.assertNotIn('available', said)
                self.assertNotIn('jsonrpc', said)

    # spectra-scenario: plugin-binary-install / The installed program does not report a version / broken gfh
    def test_broken_gfh(self):
        for lookup in ('ok', 'error'):
            for broken in (b'#!/bin/sh\nkill -KILL $$\n', b'#!/bin/sh\nexit 1\n', b'<html>', b''):
                with self.subTest(lookup=lookup, broken=broken):
                    self.serve(lookup=lookup)
                    path = self.install_old('gifthub', broken)
                    said = self.hook('gifthub')
                    self.assertIn('gfh may be broken', said)
                    self.assertNotIn('unknown', said)
                    self.assertEqual('not checked' in said, lookup == 'error')
                    rc, out = self.run_(SHELLS[0] + [self.command(said)])
                    self.assertEqual(rc, 0, out)
                    self.assertEqual(self.version_of(path), '2.0.0')

    # spectra-scenario: plugin-binary-install / The repository was renamed or transferred / transferred repository
    def test_transferred_repository(self):
        self.serve(transferred=True)
        for plugin in HOOKS:
            with self.subTest(plugin=plugin):
                self.install_old(plugin)
                self.assertRegex(self.hook(plugin), r'1\.0\.0 → v2\.0\.0 available')

    # spectra-scenario: plugin-binary-install / Many sessions start behind one address / no hook asks the API
    def test_no_hook_asks_the_api(self):
        for plugin in HOOKS:
            for sha_file in ('default', None):
                with self.subTest(plugin=plugin, sha_file=sha_file):
                    self.serve(sha_file=sha_file)
                    self.install_old(plugin)
                    self.log.write_text('')
                    self.hook(plugin)
                    asked = self.log.read_text().split()
                    self.assertTrue(asked)
                    self.assertFalse([u for u in asked if not u.startswith('https://github.com/')], asked)

    def assert_no_update(self, plugin, version='1.0.0'):
        """An installed binary and no latest version: no command, and three hooks name the installed version."""
        said = self.hook(plugin)
        self.assertNotIn('curl', said)
        self.assertNotIn('available', said)
        if plugin == 'gifthub':
            self.assertIn('gfh v%s ' % version, said)
        elif plugin in ('che-things-mcp', 'che-apple-notes-mcp'):
            self.assertRegex(said, r'v%s (installed|\(latest\))' % re.escape(version))

    # spectra-scenario: plugin-binary-install / The server is slow / lookup takes 7 seconds
    def test_lookup_takes_7_seconds(self):
        self.serve(lookup='slow')
        for plugin in HOOKS:
            with self.subTest(plugin=plugin):
                self.install_old(plugin)
                self.assert_no_update(plugin)

    # spectra-scenario: plugin-binary-install / The server is slow / requests of the hooks are limited
    def test_requests_of_the_hooks_are_limited(self):
        self.serve(sha_file=None)
        for plugin in HOOKS:
            with self.subTest(plugin=plugin):
                self.install_old(plugin)
                self.limits().write_text('')
                self.hook(plugin)
                asked = [l.split() for l in self.limits().read_text().splitlines()]
                self.assertEqual([re.sub(r'.*/(latest|expanded_assets|[^/]*\.sha256)(/.*)?$', r'\1', u) for _, u, _ in asked],
                                 ['latest', HOOKS[plugin][1] + '.sha256', 'expanded_assets'])
                self.assertEqual({limit for limit, _, _ in asked}, {'5'})

    # spectra-scenario: plugin-binary-install / The redirect names a tag of another form / redirect to a tag of another form
    def test_redirect_to_a_tag_of_another_form(self):
        for plugin in HOOKS:
            for tag in ('v2.0.0-hotfix', 'v2.0.0.1', '2.0.0'):
                with self.subTest(plugin=plugin, tag=tag):
                    self.serve(tag=tag)
                    self.install_old(plugin)
                    self.assert_no_update(plugin)

    # spectra-scenario: plugin-binary-install / The redirect leads to another site / redirect to a tag on another site
    def test_redirect_to_a_tag_on_another_site(self):
        for plugin in HOOKS:
            for site in OTHER_SITES:
                with self.subTest(plugin=plugin, site=site):
                    self.serve(tag_page=site)
                    self.install_old(plugin)
                    self.assert_no_update(plugin)


if __name__ == '__main__':
    unittest.main()
