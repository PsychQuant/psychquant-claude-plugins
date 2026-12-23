#!/usr/bin/env python3
"""The install and update commands of the SessionStart hooks (#171).

Each test runs a hook in a temporary HOME. `curl`, `claude`, `security`, `swift` and `timeout` are stand-ins that come
first in PATH, so nothing is downloaded and the real ~/bin is never read or written. The commands the hooks print are
then executed, because the defect was in what they do and not in how they look.

Run: python3 tests/binary-install/test_update_commands.py
"""
import hashlib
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
SHELLS = [s for s in (['/bin/bash', '-c'], ['/bin/zsh', '-f', '-c']) if os.path.exists(s[0])]

FAKE_CURL = r'''#!/usr/bin/env python3
import json, os, re, sys, time
c = json.load(open(os.environ['FAKE_CURL_CONFIG']))
args, url, out, limit = sys.argv[1:], '', None, 0
flags = ''.join(a[1:] for a in args if re.fullmatch(r'-[A-Za-z]+', a))
i = 0
while i < len(args):
    if args[i] == '-o': out = args[i + 1]; i += 1
    elif args[i] == '--max-time': limit = float(args[i + 1]); i += 1
    elif args[i].startswith('https://'): url = args[i]
    i += 1
open(c['log'], 'a').write(url + '\n')
open(c['log'] + '.limits', 'a').write('%g %s\n' % (limit, url))
def fail(code, text):
    if 'S' in flags or 's' not in flags: sys.stderr.write(text + '\n')
    sys.exit(code)
def send(data):
    if out: open(out, 'wb').write(data)      # like curl: an existing file keeps its inode
    else: sys.stdout.buffer.write(data)
tag = c['tag']
if url.endswith('/releases/latest'):
    if c['lookup'] == 'error': fail(22, 'curl: (22) The requested URL returned error: 403')
    if c['lookup'] == 'slow' and 0 < limit < 7: fail(28, 'curl: (28) Operation timed out')   # answers after 7 seconds
if 'I' in flags and url.endswith('/releases/latest'):
    hops = ['https://github.com/New/repo/releases/latest'] if c['transferred'] else []
    hops.append('https://github.com/New/repo/releases/tag/' + tag)
    for h in hops if 'L' in flags else hops[:1]: print('HTTP/2 301\r\nlocation: ' + h + '\r\n\r')
elif url.startswith('https://api.github.com/') and url.endswith('/releases/latest'):
    print(json.dumps({'tag_name': tag}, indent=2))
elif url.endswith('.sha256'):
    if c['sha_file'] is None: fail(22, 'curl: (22) The requested URL returned error: 404')
    send((c['sha_file'] + '\n').encode())
elif '/releases/expanded_assets/' in url:
    if c['page'] is None: fail(22, 'curl: (22) The requested URL returned error: 404')
    send(c['page'].encode())
elif '/releases/download/' + tag + '/' in url or '/releases/latest/download/' in url:
    data = open(c['asset'], 'rb').read()
    if c['mode'] == '404': fail(22, 'curl: (22) The requested URL returned error: 404')
    if c['mode'] == 'cut':
        send(data[:len(data) // 3]); fail(18, 'curl: (18) end of response with bytes missing')
    if c['mode'] == 'stall':
        send(data[:len(data) // 3]); time.sleep(30)
    send(data)
else: fail(22, 'curl: (22) unexpected URL ' + url)
'''


def program(version):
    """A stand-in for a server: prints its version. Cut to a third it prints nothing."""
    return ('#!/bin/sh\n' + '# padding\n' * 200 + 'echo %s\n' % version).encode()


def page(entries):
    """The part of releases/expanded_assets that matters: each asset's link, then its digest when it has one."""
    out = []
    for name, digest in entries:
        out.append('<a href="/New/repo/releases/download/v2.0.0/%s" rel="nofollow">' % name)
        if digest:
            out.append('<span class="Truncate-text">sha256:%s</span>\n<clipboard-copy value="sha256:%s">'
                       % (digest, digest))
    return '\n'.join(out) + '\n'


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
        self.tool('timeout', '#!/bin/sh\nshift; exec "$@"\n')
        self.tool('claude', '#!/bin/sh\nexit 1\n')
        self.tool('security', '#!/bin/sh\nexit 0\n')
        self.serve()

    def tool(self, name, text):
        path = self.tools / name
        path.write_text(text)
        path.chmod(0o755)

    def serve(self, mode='ok', sha_file='default', page=None, transferred=False, lookup='ok', tag='v2.0.0'):
        if sha_file == 'default':
            sha_file = self.sha
        (self.root / 'curl.json').write_text(json.dumps({
            'log': str(self.log), 'tag': tag, 'asset': str(self.release), 'mode': mode,
            'sha_file': sha_file, 'page': page, 'transferred': transferred,
            'lookup': lookup}))

    def environment(self):
        return {'HOME': str(self.home), 'PATH': '%s:/usr/bin:/bin:/usr/sbin:/sbin' % self.tools,
                'FAKE_CURL_CONFIG': str(self.root / 'curl.json'), 'LC_ALL': 'en_US.UTF-8', 'TMPDIR': str(self.root)}

    def run_(self, argv, **kw):
        # errors='replace': whoever reads the output as text sees invalid UTF-8 this way
        p = subprocess.run(argv, cwd=self.cwd, env=self.environment(), stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, encoding='utf-8', errors='replace', timeout=60, **kw)
        return p.returncode, p.stdout

    def hook(self, plugin):
        return self.run_(['/bin/bash', str(PLUGINS / plugin / HOOKS[plugin][0])])[1]

    def installed(self, plugin):
        return self.home / 'bin' / HOOKS[plugin][1]

    def install_old(self, plugin):
        path = self.installed(plugin)
        shutil.rmtree(path.parent, ignore_errors=True)
        path.parent.mkdir()
        path.write_bytes(program('1.0.0'))
        path.chmod(0o755)
        return path

    def skip_if_found_elsewhere(self, plugin):
        for name in (HOOKS[plugin][1], plugin):
            if os.path.exists('/usr/local/bin/' + name):
                self.skipTest('/usr/local/bin/%s is installed on this machine' % name)

    def command(self, output):
        lines = [l for l in output.splitlines() if 'curl -fsSL' in l]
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

    # spectra-scenario: plugin-binary-install / The binary is not installed / first install into a missing directory
    def test_first_install_into_a_missing_directory(self):
        for plugin in ('che-apple-notes-mcp', 'gifthub'):
            for shell in SHELLS:
                with self.subTest(plugin=plugin, shell=shell[0]):
                    self.skip_if_found_elsewhere(plugin)
                    shutil.rmtree(self.home / 'bin', ignore_errors=True)
                    rc, out = self.run_(shell + [self.command(self.hook(plugin))])
                    self.assertEqual(rc, 0, out)
                    self.assertEqual(self.version_of(self.installed(plugin)), '2.0.0')

    # spectra-scenario: plugin-binary-install / The binary was found outside the directory of the wrapper / duckdb found in a second directory
    def test_duckdb_found_in_a_second_directory(self):
        self.skip_if_found_elsewhere('che-duckdb-mcp')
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
            self.assertIn('curl: (22)', out)
            self.assert_untouched(path, inode)
        self.each_update(check)

    # spectra-scenario: plugin-binary-install / The transfer stops part-way / download is cut off
    def test_download_is_cut_off(self):
        self.serve(mode='cut')
        def check(path, inode, rc, out):
            self.assertNotEqual(rc, 0, out)
            self.assertIn('curl: (18)', out)
            self.assert_untouched(path, inode)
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

    # spectra-scenario: plugin-binary-install / The latest tag has another form / tags of another form
    def test_tags_of_another_form(self):
        for plugin in ('che-duckdb-mcp', 'che-zotero-mcp'):
            for tag in ('v2.0.0-hotfix', 'v2.0.0.1'):
                with self.subTest(plugin=plugin, tag=tag):
                    self.serve(tag=tag)
                    self.install_old(plugin)
                    said = self.hook(plugin)
                    self.assertIn('/releases/latest/download/', self.command(said))
                    self.assertIn('not checked', said)

    # spectra-scenario: plugin-binary-install / The latest version is unknown / version lookup fails before a first install
    def test_version_lookup_fails_before_a_first_install(self):
        self.serve(lookup='error')
        for plugin in ('che-apple-notes-mcp', 'gifthub'):
            with self.subTest(plugin=plugin):
                self.skip_if_found_elsewhere(plugin)
                shutil.rmtree(self.home / 'bin', ignore_errors=True)
                said = self.hook(plugin)
                self.assertIn('/releases/latest/download/', self.command(said))
                self.assertNotIn(self.sha, said)
                self.assertIn('not checked', said)
                rc, out = self.run_(SHELLS[0] + [self.command(said)])
                self.assertEqual(rc, 0, out)
                self.assertEqual(self.version_of(self.installed(plugin)), '2.0.0')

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

    def test_the_checksum_lookup_does_not_use_the_api(self):
        for plugin in HOOKS:
            with self.subTest(plugin=plugin):
                self.install_old(plugin)
                self.log.write_text('')
                self.hook(plugin)
                api = [u for u in self.log.read_text().split() if u.startswith('https://api.github.com/')]
                self.assertTrue(all(u.endswith('/releases/latest') for u in api) and len(api) <= 1, api)


class OtherInstalls(Case):
    # spectra-scenario: plugin-binary-install / Automatic install of che-things-mcp / automatic install succeeds and fails visibly
    def test_automatic_install_of_things(self):
        self.skip_if_found_elsewhere('che-things-mcp')
        path = self.installed('che-things-mcp')
        self.serve(mode='404')
        hook = ['/bin/bash', str(PLUGINS / 'che-things-mcp' / HOOKS['che-things-mcp'][0])]
        p = subprocess.run(hook, cwd=self.cwd, env=self.environment(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           encoding='utf-8')
        # Claude Code passes on what a SessionStart hook prints on stdout, and only when it ends with status 0
        self.assertEqual((p.returncode, p.stderr), (0, ''))
        self.assertIn('curl: (22)', p.stdout)
        self.assertIn('❌', p.stdout)
        self.assertEqual(list(path.parent.iterdir()), [])
        self.serve()
        said = self.hook('che-things-mcp')
        self.assertIn('✅ Installed', said)
        self.assertNotIn('OK', said)
        self.assertEqual(self.version_of(path), '2.0.0')
        self.assert_only_file(path)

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
        copies = {}
        for plugin, (hook, _) in HOOKS.items():
            found = re.findall(r'^set_release_command\(\) \{\n.*?^\}\n', (PLUGINS / plugin / hook).read_text(),
                               re.M | re.S)
            self.assertEqual(len(found), 1, plugin)
            copies[plugin] = found[0]
        self.assertEqual(len(set(copies.values())), 1, 'set_release_command differs between the hooks')

    # spectra-scenario: plugin-binary-install / The repository was renamed or transferred / transferred repository
    def test_transferred_repository(self):
        self.serve(transferred=True)
        for plugin in ('che-things-mcp', 'che-apple-notes-mcp'):
            with self.subTest(plugin=plugin):
                self.install_old(plugin)
                self.assertIn('v1.0.0 → v2.0.0 available', self.hook(plugin))

    # spectra-scenario: plugin-binary-install / The server is slow / lookup takes 7 seconds
    def test_lookup_takes_7_seconds(self):
        self.serve(lookup='slow')
        for plugin in ('che-things-mcp', 'che-apple-notes-mcp'):
            with self.subTest(plugin=plugin):
                self.install_old(plugin)
                said = self.hook(plugin)
                self.assertIn('v1.0.0 installed', said)
                self.assertNotIn('Update:', said)

    # spectra-scenario: plugin-binary-install / The server is slow / checksum requests are limited
    def test_checksum_requests_are_limited(self):
        self.serve(sha_file=None)
        for plugin in HOOKS:
            with self.subTest(plugin=plugin):
                self.install_old(plugin)
                limits = Path(str(self.log) + '.limits')
                limits.write_text('')
                self.hook(plugin)
                asked = [l.split() for l in limits.read_text().splitlines()]
                checksum = [limit for limit, url in asked if url.endswith('.sha256') or '/expanded_assets/' in url]
                self.assertEqual(checksum, ['5', '5'])
                redirect = [limit for limit, url in asked if url.startswith('https://github.com/')
                            and url.endswith('/releases/latest')]
                self.assertEqual(redirect, ['5'] if plugin in ('che-things-mcp', 'che-apple-notes-mcp') else [])

    # spectra-scenario: plugin-binary-install / The redirect names a tag of another form / redirect to a tag of another form
    def test_redirect_to_a_tag_of_another_form(self):
        for plugin in ('che-things-mcp', 'che-apple-notes-mcp'):
            for tag in ('v2.0.0-hotfix', 'v2.0.0.1', '2.0.0'):
                with self.subTest(plugin=plugin, tag=tag):
                    self.serve(tag=tag)
                    self.install_old(plugin)
                    said = self.hook(plugin)
                    self.assertIn('v1.0.0 installed', said)
                    self.assertNotIn('Update:', said)


if __name__ == '__main__':
    unittest.main()
