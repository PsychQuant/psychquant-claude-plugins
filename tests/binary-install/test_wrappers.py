#!/usr/bin/env python3
"""The first download and the updates in the MCP wrappers (#170), and the hooks with the real curl (#175).

Each test runs a real wrapper in a temporary HOME with the stand-ins of test_update_commands.py, so nothing is
downloaded and the real ~/bin is never read or written.

Run: python3 tests/binary-install/test_wrappers.py
"""
import hashlib
import http.server
import os
import re
import shutil
import signal
import subprocess
import threading
import time
import unittest
from urllib.parse import urlsplit

import test_update_commands as base

# plugin -> asset
WRAPPERS = {
    'agent-cacher': 'cacher-mcp-arm64-macos',
    'che-apple-notes-mcp': 'CheAppleNotesMCP',
    'che-biblatex-mcp': 'CheBiblatexMCP',
    'che-duckdb-mcp': 'CheDuckDBMCP',
    'che-pixel-mcp': 'ChePixelMCP',
    'che-svg-mcp': 'CheSvgMCP',
    'che-things-mcp': 'CheThingsMCP',
    'che-xcode-mcp': 'CheXcodeMCP',
    'che-zotero-mcp': 'CheZoteroMCP',
}
INSTALLED_AS = {'agent-cacher': 'cacher-mcp'}       # the others are installed under the name of their asset
BLOCK = re.compile(r'^# --- Install from a GitHub release ---\n.*?^# --- End of: install from a GitHub release ---\n',
                   re.M | re.S)


def wrapper(plugin):
    return base.PLUGINS / plugin / 'bin' / (INSTALLED_AS.get(plugin, plugin) + '-wrapper.sh')


wanted = base.named_release         # the plugin has version numbers of its own (#176, #190, #195)


class Case(base.Case):
    def setUp(self):
        super().setUp()
        self.tool('security', '#!/bin/sh\necho key\n')      # the zotero wrapper needs a key

    def environment(self):
        return dict(super().environment(), ASC_KEY_ID='x', ASC_ISSUER_ID='x', ASC_PRIVATE_KEY_PATH='/dev/null')

    def path(self, plugin):
        return self.home / 'bin' / INSTALLED_AS.get(plugin, WRAPPERS[plugin])

    def sidecar(self, plugin):
        return self.home / 'bin' / ('.%s.version' % self.path(plugin).name)

    def prepare(self, plugin, installed):
        """An empty ~/bin, or version 1.0.0 recorded as 0.0.1. The other program of agent-cacher is in a second directory,
        as the specification says for the Examples about all wrappers, so that its wrapper has only the server to install;
        `TwoPrograms` is about both. For the same reason che-zotero-mcp has its second file; `GPUCode` is about that one."""
        if plugin == 'agent-cacher':
            cli = self.home / '.local' / 'bin' / 'cacher'
            cli.parent.mkdir(parents=True, exist_ok=True)
            cli.write_bytes(base.program('1.0.0'))
            cli.chmod(0o755)
        if (self.home / 'bin').is_symlink():
            (self.home / 'bin').unlink()
        shutil.rmtree(self.home / 'bin', ignore_errors=True)
        self.log.write_text('')
        if installed:
            self.path(plugin).parent.mkdir()
            self.path(plugin).write_bytes(base.program('1.0.0'))
            self.path(plugin).chmod(0o755)
            self.sidecar(plugin).write_text('0.0.1\n')
        if plugin == 'che-zotero-mcp':
            (self.home / 'bin').mkdir(exist_ok=True)
            (self.home / 'bin' / 'mlx.metallib').write_text('of another program')

    def start(self, plugin, script=None):
        """Exit status and all output. The messages of a wrapper are on stderr: stdout belongs to the MCP protocol."""
        p = subprocess.run(['/bin/bash', str(script or self.plugin(plugin) / 'bin' / wrapper(plugin).name)], cwd=self.cwd, env=self.environment(),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding='utf-8', timeout=60)
        self.assertIn(p.stdout, ('', '1.0.0\n', '2.0.0\n'))
        return p.returncode, p.stderr + p.stdout

    def urls(self):
        return self.log.read_text().split()

    def assert_no_api_request(self):
        self.assertEqual({urlsplit(u)[:2] for u in self.urls()}, {('https', 'github.com')})

    def files(self, plugin):
        """What is in ~/bin, without the file that `prepare` puts there for che-zotero-mcp."""
        return sorted(p.name for p in self.path(plugin).parent.iterdir() if (plugin, p.name) != ('che-zotero-mcp', 'mlx.metallib'))

    def each(self, check, installed=(False, True)):
        for plugin in WRAPPERS:
            for has in installed:
                with self.subTest(plugin=plugin, installed=has):
                    self.prepare(plugin, has)
                    check(plugin, has)

    def assert_failure(self, plugin, installed, text):
        """The wrapper says why, and the old version still runs when there is one."""
        inode = self.path(plugin).stat().st_ino if installed else None
        rc, out = self.start(plugin)
        self.assertIn(text, out)
        if installed:
            self.assertEqual(rc, 0, out)
            self.assertRegex(out, r'WARNING — .*%s.*Keeping the existing binary\n' % re.escape(text))
            self.assertEqual(out.splitlines()[-1], '1.0.0')
            self.assertEqual(self.path(plugin).stat().st_ino, inode)
            self.assertEqual(self.sidecar(plugin).read_text().strip(), '0.0.1')
            self.assertEqual(self.files(plugin), sorted([self.path(plugin).name, self.sidecar(plugin).name]))
        else:
            self.assertEqual(rc, 1, out)
            self.assertRegex(out, 'ERROR — .*' + re.escape(text))
            self.assertIn('Install manually', out)
            self.assertEqual(self.files(plugin), [])
        self.assert_no_api_request()
        return out


class Installs(Case):
    # spectra-scenario: plugin-binary-install / A wrapper needs a version that is not installed / all wrappers install and update
    def test_all_wrappers_install_and_update(self):
        def check(plugin, installed):
            self.serve(tag='v' + wanted(plugin))
            keep = open(self.path(plugin), 'rb') if installed else None
            inode = self.path(plugin).stat().st_ino if installed else None
            rc, out = self.start(plugin)
            if keep:
                keep.close()
            self.assertEqual(rc, 0, out)
            self.assertEqual(out.splitlines()[-1], '2.0.0')
            self.assertIn('installed v' + wanted(plugin), out)
            self.assertNotEqual(self.path(plugin).stat().st_ino, inode)
            self.assertEqual(self.path(plugin).stat().st_mode & 0o777, 0o755)
            self.assertEqual(self.sidecar(plugin).read_text().strip(), wanted(plugin))
            self.assertEqual(self.files(plugin), sorted([self.path(plugin).name, self.sidecar(plugin).name]))
            self.assert_no_api_request()
            self.log.write_text('')
            self.assertEqual(self.start(plugin), (0, '2.0.0\n'))
            self.assertEqual(self.urls(), [])
        self.each(check)

    # spectra-scenario: plugin-binary-install / The wanted version has no such file / fall back to the latest release
    def test_fall_back_to_the_latest_release(self):
        self.serve(tag='v99.0.0', transferred=True)
        def check(plugin, installed):
            rc, out = self.start(plugin)
            self.assertEqual(rc, 0, out)
            self.assertEqual(out.splitlines()[-1], '2.0.0')
            self.assertIn('installed the latest release, v99.0.0 (v%s does not have the file)' % wanted(plugin), out)
            self.assertEqual(self.sidecar(plugin).read_text().strip(), wanted(plugin))
            base_url = '/releases/download/v%s/' + WRAPPERS[plugin]
            self.assertEqual([re.sub(r'.*(?=/releases/)', '', u) for u in self.urls() if u.endswith('/' + WRAPPERS[plugin])],
                             [base_url % wanted(plugin), base_url % '99.0.0'])
        self.each(check)

    # spectra-scenario: plugin-binary-install / The latest tag cannot be read / latest release without a readable tag
    def test_latest_release_without_a_readable_tag(self):
        self.serve(tag='2.0.0-hotfix')
        def check(plugin, installed):
            rc, out = self.start(plugin)
            self.assertEqual(rc, 0, out)
            self.assertEqual(out.splitlines()[-1], '2.0.0')
            self.assertRegex(out, 'installed the latest release .*not checked')
            self.assertTrue(any(u.endswith('/releases/latest/download/' + WRAPPERS[plugin]) for u in self.urls()))
        self.each(check)

    # spectra-scenario: plugin-binary-install / The latest tag cannot be read / latest release on another site
    def test_latest_release_on_another_site(self):
        for site in base.OTHER_SITES:
            self.serve(tag='v99.0.0', tag_page=site)
            def check(plugin, installed):
                rc, out = self.start(plugin)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                self.assertNotIn('99.0.0', out)
                self.assertRegex(out, 'installed the latest release .*not checked')
                self.assertTrue(any(u.endswith('/releases/latest/download/' + WRAPPERS[plugin]) for u in self.urls()))
            self.each(check, installed=(True,))

    # spectra-scenario: plugin-binary-install / A wrapper cannot check its download / unchecked wrapper download is announced
    def test_unchecked_wrapper_download_is_announced(self):
        def check(plugin, installed):
            self.serve(sha_file=None, tag='v' + wanted(plugin))
            rc, out = self.start(plugin)
            self.assertEqual(rc, 0, out)
            self.assertIn('not checked', out)
            self.assertEqual(out.splitlines()[-1], '2.0.0')
        self.each(check)

    # spectra-scenario: plugin-binary-install / The checksum of a wrapper download is only on the release page / wrapper reads the digest from the release page
    def test_wrapper_reads_the_digest_from_the_release_page(self):
        def check(plugin, installed):
            tag = 'v' + wanted(plugin)
            asset = WRAPPERS[plugin]
            for digest, good in ((self.sha, True), ('b' * 64, False)):
                self.prepare(plugin, installed)
                self.serve(sha_file=None, tag=tag, page=base.page([('other', 'a' * 64), (asset, digest)], tag))
                if good:
                    out = self.start(plugin)[1]
                    self.assertNotIn('not checked', out)
                    self.assertEqual(out.splitlines()[-1], '2.0.0')
                else:
                    self.assert_failure(plugin, installed, 'does not match its published SHA-256')
        self.each(check)

    # spectra-scenario: plugin-binary-install / The plugin and its binary have different version numbers / plugin version 9.9.9
    def test_plugin_version_9_9_9(self):
        def check(plugin, installed):
            (self.plugin(plugin) / '.claude-plugin/plugin.json').write_text('{"version": "9.9.9"}')
            version = wanted(plugin)
            self.serve(tag='v' + version)
            rc, out = self.start(plugin)
            self.assertEqual(rc, 0, out)
            self.assertIn('installed v%s\n' % version, out)
            self.assertEqual(self.sidecar(plugin).read_text().strip(), version)
        self.each(check)

    # spectra-scenario: plugin-binary-install / A session is older than the installed plugin / old session after an update or a rollback
    def test_old_session_after_an_update_or_a_rollback(self):
        def check(plugin, installed):
            self.serve(tag='v' + wanted(plugin))
            marker = self.plugin(plugin) / '.orphaned_at'
            for version in ('99.0.0', '0.0.1'):
                self.prepare(plugin, installed)
                self.sidecar(plugin).write_text(version + '\n')
                marker.write_text('1766500000000')
                inode = self.path(plugin).stat().st_ino
                rc, out = self.start(plugin)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '1.0.0'), out)
                self.assertIn('no longer the installed one', out)
                self.assertIn('(v%s, this session\'s plugin wants v%s)' % (version, wanted(plugin)), out)
                self.assertEqual(self.urls(), [])
                self.assertEqual(self.path(plugin).stat().st_ino, inode)
                self.assertEqual(self.sidecar(plugin).read_text(), version + '\n')
                # Claude Code removes the mark when the user goes back to this version of the plugin
                marker.unlink()
                rc, out = self.start(plugin)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                self.assertEqual(self.sidecar(plugin).read_text().strip(), wanted(plugin))
        self.each(check, installed=(True,))

    # spectra-scenario: plugin-binary-install / A session is older than the installed plugin / old session without a binary
    def test_old_session_without_a_binary(self):
        def check(plugin, installed):
            self.serve(tag='v' + wanted(plugin))
            (self.plugin(plugin) / '.orphaned_at').write_text('1766500000000')
            rc, out = self.start(plugin)
            self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
            self.assertEqual(self.sidecar(plugin).read_text().strip(), wanted(plugin))
        self.each(check, installed=(False,))

    # spectra-scenario: plugin-binary-install / The plugin and its binary have different version numbers / record of a version without a release
    def test_record_of_a_version_without_a_release(self):
        def check(plugin, installed):
            for mode in ('offline', 'ok'):
                self.serve(mode=mode, tag='v' + wanted(plugin))
                self.sidecar(plugin).write_text('9.9.9\n')
                rc, out = self.start(plugin)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '1.0.0' if mode == 'offline' else '2.0.0'), out)
                self.assertEqual(self.sidecar(plugin).read_text().strip(), '9.9.9' if mode == 'offline' else wanted(plugin))
        self.each(check, installed=(True,))

    # spectra-scenario: plugin-binary-install / The plugin and its binary have different version numbers / wrapper without plugin.json
    def test_wrapper_without_plugin_json(self):
        def check(plugin, installed):
            self.serve(tag='v' + wanted(plugin))
            script = self.root / plugin / 'bin' / 'wrapper.sh'
            script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(wrapper(plugin), script)
            rc, out = self.start(plugin, script)
            self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
            self.assertEqual(self.sidecar(plugin).read_text().strip(), wanted(plugin))
        self.each(check)

    # spectra-scenario: plugin-binary-install / A hook installs before the wrapper starts / first install by a hook
    def test_first_install_by_a_hook(self):
        homes = self.root / 'first home', self.root / '王小明 $家'
        for self.home in homes:
            self.home.mkdir()
            for plugin in base.FIRST_INSTALL:
                with self.subTest(home=self.home.name, plugin=plugin):
                    self.serve(tag='v99.0.0', older='v' + wanted(plugin))       # a release newer than the wrapper wants
                    self.log.write_text('')
                    said = self.hook(plugin)
                    if plugin != 'che-things-mcp':          # which runs the command itself
                        self.assertEqual(self.run_(base.SHELLS[-1] + [self.command(said)])[0], 0)
                    self.assertNotIn('v99.0.0', self.log.read_text())
                    self.assertEqual(self.version_of(self.path(plugin)), '2.0.0')
                    self.assertEqual(self.sidecar(plugin).read_text().strip(), wanted(plugin))
                    self.assertEqual(self.files(plugin), sorted([self.path(plugin).name, self.sidecar(plugin).name]))
                    self.log.write_text('')
                    self.assertEqual((self.start(plugin), self.urls()), ((0, '2.0.0\n'), []))
                    self.path(plugin).unlink()
                    self.sidecar(plugin).unlink()

    # spectra-scenario: plugin-binary-install / A hook installs before the wrapper starts / record of an earlier install
    def test_record_of_an_earlier_install(self):
        for plugin in base.FIRST_INSTALL:
            for mode, options in ((0o644, []), (0o644, ['-o', 'noclobber']), (0o444, [])):
                for shell in base.SHELLS:
                    with self.subTest(plugin=plugin, mode=oct(mode), options=options, shell=shell[0]):
                        self.serve(tag='v' + wanted(plugin))
                        self.prepare(plugin, False)
                        self.path(plugin).parent.mkdir()
                        self.sidecar(plugin).write_text('0.0.1\n')
                        self.sidecar(plugin).chmod(mode)
                        said = self.hook(plugin)
                        if plugin == 'che-things-mcp':          # which runs the command itself, in its own shell
                            self.assertIn('Installed CheThingsMCP', said)
                        else:
                            rc, out = self.run_(shell[:1] + options + shell[1:] + [self.command(said)])
                            self.assertEqual(rc, 0, out)
                        self.assertEqual(self.version_of(self.path(plugin)), '2.0.0')
                        self.assertEqual(self.sidecar(plugin).read_text().strip(), '0.0.1' if mode == 0o444 else wanted(plugin))

    # spectra-scenario: plugin-binary-install / A hook installs before the wrapper starts / first install by a hook fails
    def test_first_install_by_a_hook_fails(self):
        for plugin in base.FIRST_INSTALL:
            for mode, sha_file in (('404', self.sha), ('cut', None), ('ok', '0' * 64)):
                for record in (None, '0.0.1\n'):
                    with self.subTest(plugin=plugin, mode=mode, record=record):
                        self.serve(mode=mode, sha_file=sha_file, tag='v' + wanted(plugin))
                        self.prepare(plugin, False)
                        self.path(plugin).parent.mkdir()
                        if record:
                            self.sidecar(plugin).write_text(record)
                        said = self.hook(plugin)
                        if plugin != 'che-things-mcp':
                            self.assertNotEqual(self.run_(base.SHELLS[0] + [self.command(said)])[0], 0)
                        self.assertEqual(self.files(plugin), [self.sidecar(plugin).name] if record else [])
                        if record:
                            self.assertEqual(self.sidecar(plugin).read_text(), record)

    # spectra-scenario: plugin-binary-install / The server of a wrapper download is slow / requests of the wrappers are limited
    def test_requests_of_the_wrappers_are_limited(self):
        self.serve(sha_file=None, tag='v99.0.0')
        def check(plugin, installed):
            self.limits().write_text('')
            self.start(plugin)
            asked = [l.split() for l in self.limits().read_text().splitlines()]
            asset = '/' + WRAPPERS[plugin]
            self.assertEqual([(limit, connect) for limit, url, connect in asked if url.endswith(asset)],
                             [('300', '10')] * 2)
            self.assertEqual([limit for limit, url, _ in asked if not url.endswith(asset)], ['10'] * 3)
        self.each(check)


    # spectra-scenario: plugin-binary-install / The path of the binary has special characters / unusual home directories
    def test_unusual_home_directories(self):
        homes = [self.root / name for name in ('王小明 家', 'a\\b', "it's", '$x`y;z', '-n *')]
        for home in homes:
            home.mkdir()
            self.home = home
            with self.subTest(home=home.name):
                def check(plugin, installed):
                    self.serve(tag='v' + wanted(plugin))
                    rc, out = self.start(plugin)
                    self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                    self.assertNotIn('not checked', out)
                    self.assertEqual(self.files(plugin), sorted([self.path(plugin).name, self.sidecar(plugin).name]))
                self.each(check, installed=(False,))


class Failures(Case):
    # spectra-scenario: plugin-binary-install / A wrapper cannot download / each reason is shown
    def test_each_reason_is_shown(self):
        for mode, text, sha_file in (('403', 'GitHub refused the request (HTTP 403)', self.sha),
                                     ('429', 'GitHub refused the request (HTTP 429)', self.sha),
                                     ('404', 'HTTP 404', self.sha), ('500', 'HTTP 500', self.sha),
                                     ('offline', 'curl: (6)', self.sha), ('cut', 'curl: (18)', self.sha),
                                     # without a checksum only the exit status of curl tells it
                                     ('cut', 'curl: (18)', None), ('untrusted', 'curl: (60)', self.sha)):
            def check(plugin, installed):
                self.serve(mode=mode, sha_file=sha_file, tag='v' + wanted(plugin))
                self.assert_failure(plugin, installed, text)
                tried = [u for u in self.urls() if '/download/' in u and not u.endswith('.sha256')]
                self.assertEqual(len(tried), 2 if mode == '404' else 1, tried)
            with self.subTest(mode=mode, sha_file=sha_file):
                self.each(check)

    # spectra-scenario: plugin-binary-install / A wrapper gets another file than the published one / wrong content is refused by a wrapper
    def test_wrong_content_is_refused_by_a_wrapper(self):
        def check(plugin, installed):
            self.serve(sha_file='0' * 64 + '  asset', tag='v' + wanted(plugin))
            self.assert_failure(plugin, installed, 'does not match its published SHA-256')
        self.each(check)

    # spectra-scenario: plugin-binary-install / The network answers with a page of its own / page in place of the binary
    def test_page_in_place_of_the_binary(self):
        for page in ('<!DOCTYPE html>\n<html>log in</html>\n', '\n <html>', '{"message": "blocked"}', '#', '',
                     ' #!/bin/sh\n'):
            def check(plugin, installed):
                self.serve(mode='page', page=page)
                self.assert_failure(plugin, installed, 'not a program')
                self.serve(tag='v' + wanted(plugin))
                self.assertEqual(self.start(plugin)[1].splitlines()[-1], '2.0.0')
            with self.subTest(page=page):
                self.each(check)

    # spectra-scenario: plugin-binary-install / The release is a Mach-O file / both kinds of Mach-O file are installed
    def test_both_kinds_of_mach_o_file_are_installed(self):
        for magic in ('cafebabe', 'cffaedfe'):              # for several processors, and for one
            data = bytes.fromhex(magic) + bytes(60)         # enough for the check, but it does not run
            self.release.write_bytes(data)
            self.sha = hashlib.sha256(data).hexdigest()
            def check(plugin, installed):
                self.serve(tag='v' + wanted(plugin))
                out = self.start(plugin)[1]
                self.assertIn('installed v%s\n' % wanted(plugin), out)
                self.assertEqual(self.path(plugin).read_bytes(), data)
                self.assertEqual(self.sidecar(plugin).read_text().strip(), wanted(plugin))
            with self.subTest(magic=magic):
                self.each(check)

    # spectra-scenario: plugin-binary-install / A wrapper cannot compute a checksum / shasum does not run
    def test_shasum_does_not_run(self):
        self.tool('shasum', '#!/bin/sh\nexit 2\n')
        def check(plugin, installed):
            self.serve(tag='v' + wanted(plugin))
            out = self.assert_failure(plugin, installed, 'could not be computed')
            self.assertNotIn('does not match', out)
        self.each(check)

    # spectra-scenario: plugin-binary-install / Another session installs the binary during the download / start the copy of the other session
    def test_start_the_copy_of_the_other_session(self):
        def check(plugin, installed):
            self.path(plugin).parent.mkdir(exist_ok=True)
            self.serve(tag='v' + wanted(plugin), other_session=str(self.path(plugin)))
            rc, out = self.start(plugin)
            self.assertEqual(rc, 0, out)
            self.assertIn('Keeping the existing binary\n', out)
            self.assertEqual(out.splitlines()[-1], '2.0.0')
        self.each(check, installed=(False,))

    # spectra-scenario: plugin-binary-install / An earlier wrapper was killed / leftovers are removed
    def test_leftovers_are_removed(self):
        def check(plugin, installed):
            self.serve(tag='v' + wanted(plugin))
            if installed:                   # the case of a symbolic link
                shutil.rmtree(self.home / 'bin')
                shutil.rmtree(self.home / 'real', ignore_errors=True)
                (self.home / 'real').mkdir()
                (self.home / 'bin').symlink_to('real')
            self.path(plugin).parent.mkdir(exist_ok=True)
            old, new = (self.path(plugin).with_name(self.path(plugin).name + '.download.' + x) for x in ('aaaaaa', 'bbbbbb'))
            for f in (old, new):
                f.write_text('part')
            os.utime(old, (time.time() - 7200,) * 2)
            self.assertEqual(self.start(plugin)[0], 0)
            self.assertEqual((old.exists(), new.exists()), (False, True))
        self.each(check)


class GPUCode(Case):
    """che-zotero-mcp needs mlx.metallib beside its server. Other programs in ~/bin can use a file of the same name."""
    PLUGIN = 'che-zotero-mcp'

    def setUp(self):
        super().setUp()
        self.file = self.home / 'bin' / 'mlx.metallib'
        self.serve(tag='v' + wanted(self.PLUGIN))
        self.script = self.plugin(self.PLUGIN) / 'bin' / wrapper(self.PLUGIN).name
        # the stand-in for curl sends the same file for every asset
        text, count = re.subn(r'^METALLIB_SHA256="[0-9a-f]{64}"$', 'METALLIB_SHA256="%s"' % self.sha, self.script.read_text(), flags=re.M)
        self.assertEqual(count, 1)
        self.script.write_text(text)

    def put(self, server, content=None):
        """~/bin with the server ('wanted', 'old' or None) and with a file that is there already, or without one."""
        shutil.rmtree(self.home / 'bin', ignore_errors=True)
        (self.home / 'bin').mkdir()
        self.log.write_text('')
        self.limits().write_text('')
        if server:
            self.path(self.PLUGIN).write_bytes(base.program('2.0.0' if server == 'wanted' else '1.0.0'))
            self.path(self.PLUGIN).chmod(0o755)
            self.sidecar(self.PLUGIN).write_text(wanted(self.PLUGIN) if server == 'wanted' else '1.17.2')
        if content is not None:
            self.file.write_text(content)

    def asked(self):
        return [u for u in self.urls() if u.endswith('/mlx.metallib')]

    # spectra-scenario: plugin-binary-install / The server needs a second file / file that is missing
    def test_file_that_is_missing(self):
        for server in (None, 'old', 'wanted'):
            with self.subTest(server=server):
                self.put(server)
                rc, out = self.start(self.PLUGIN)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                self.assertIn('installed mlx.metallib', out)
                self.assertEqual(self.file.read_bytes(), self.release.read_bytes())
                self.assertRegex(self.asked()[0], r'^https://github\.com/[^/]+/[^/]+/releases/download/v%s/mlx\.metallib$' % re.escape(wanted(self.PLUGIN)))
                self.assertEqual(len(self.asked()), 1)
                self.assertEqual({l.split()[0] for l in self.limits().read_text().splitlines() if '/mlx.metallib' in l}, {'20'})
                self.assertEqual(sorted(p.name for p in self.file.parent.iterdir()), ['.CheZoteroMCP.version', 'CheZoteroMCP', 'mlx.metallib'])
                self.log.write_text('')
                self.assertEqual((self.start(self.PLUGIN), self.urls()), ((0, '2.0.0\n'), []))

    # spectra-scenario: plugin-binary-install / The server needs a second file / file that is there
    def test_file_that_is_there(self):
        for server in (None, 'old', 'wanted'):
            for kind in ('file', 'link', 'broken link'):
                with self.subTest(server=server, kind=kind):
                    self.put(server, 'of another program' if kind == 'file' else None)
                    if kind != 'file':
                        target = self.root / 'other.metallib'
                        target.write_text('of another program')
                        self.file.symlink_to(target)
                        if kind == 'broken link':
                            target.unlink()
                    before = self.file.lstat()
                    rc, out = self.start(self.PLUGIN)
                    self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                    self.assertEqual(self.asked(), [])
                    self.assertEqual((self.file.lstat().st_ino, self.file.lstat().st_mtime_ns), (before.st_ino, before.st_mtime_ns))
                    if kind != 'broken link':
                        self.assertEqual(self.file.read_text(), 'of another program')

    # spectra-scenario: plugin-binary-install / The server needs a second file / file that cannot be installed
    def test_file_that_cannot_be_installed(self):
        for mode, reason in (('offline', 'curl: (6)'), ('404', 'HTTP 404'), ('page', 'SHA-256'), ('cut', 'curl: (18)'), ('other content', 'SHA-256'),
                             ('no shasum', 'shasum')):
            with self.subTest(mode=mode):
                self.put('wanted')
                self.serve(mode='ok' if mode in ('other content', 'no shasum') else mode, page='<html>log in</html>', tag='v' + wanted(self.PLUGIN))
                if mode == 'other content':
                    self.release.write_bytes(base.program('3.0.0'))
                if mode == 'no shasum':
                    self.tool('shasum', '#!/bin/sh\nexit 127\n')
                self.assert_missing(self.start(self.PLUGIN), reason)
                (self.tools / 'shasum').unlink(missing_ok=True)
                self.release.write_bytes(base.program('2.0.0'))
                self.serve(tag='v' + wanted(self.PLUGIN))
                self.assertIn('installed mlx.metallib', self.start(self.PLUGIN)[1])         # the next start tries again

    def assert_missing(self, result, reason, left=0):
        """The server runs, the reason is on standard error, and ~/bin has only the server (and `left` temporary files)."""
        rc, out = result
        self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
        self.assertRegex(out, r'WARNING — mlx\.metallib was not installed: .*' + re.escape(reason))
        self.assertIn('emantic search', out)
        self.assertNotIn('installed mlx.metallib', out)
        names = [p.name for p in self.file.parent.iterdir()]
        self.assertEqual(sorted(n for n in names if '.download.' not in n), ['.CheZoteroMCP.version', 'CheZoteroMCP'])
        self.assertEqual(len(names), 2 + left)

    def during_the_download(self, command):
        """A shell command that runs in ~/bin when curl starts."""
        self.tool('curl', '#!/bin/sh\ncd "$HOME/bin" && { %s; }\nexec other-curl "$@"\n' % command)
        self.tool('other-curl', base.FAKE_CURL)

    # spectra-scenario: plugin-binary-install / The server needs a second file / directory that cannot be written
    @unittest.skipIf(os.geteuid() == 0, 'root can write everywhere')
    def test_directory_that_cannot_be_written(self):
        for when in ('before', 'after the download'):
            with self.subTest(when=when):
                self.put('wanted')
                self.serve(tag='v' + wanted(self.PLUGIN))
                if when == 'before':
                    self.file.parent.chmod(0o555)
                else:
                    self.tool('other-curl', base.FAKE_CURL)
                    self.tool('curl', '#!/bin/sh\nother-curl "$@"\nstatus=$?\nchmod 555 "$HOME/bin"\nexit $status\n')
                try:
                    result = self.start(self.PLUGIN)
                finally:
                    self.file.parent.chmod(0o755)
                self.assert_missing(result, 'ermission denied', left=int(when != 'before'))    # which a later start removes

    # spectra-scenario: plugin-binary-install / The server needs a second file / file put there during the download
    def test_file_put_there_during_the_download(self):
        for kind, command in (('file', 'printf "of another program" >mlx.metallib'), ('broken link', 'ln -s gone mlx.metallib'), ('directory', 'mkdir mlx.metallib')):
            with self.subTest(kind=kind):
                self.put('wanted')
                self.serve(tag='v' + wanted(self.PLUGIN))
                self.during_the_download(command)
                rc, out = self.start(self.PLUGIN)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                self.assertNotIn('installed', out)
                self.assertIn('another program put', out)
                self.assertEqual({'file': self.file.is_file(), 'broken link': self.file.is_symlink(), 'directory': self.file.is_dir()}[kind], True)
                if kind == 'file':
                    self.assertEqual(self.file.read_text(), 'of another program')
                if kind == 'directory':
                    self.assertEqual(list(self.file.iterdir()), [])
                self.assertEqual(len(list(self.file.parent.iterdir())), 3)

    # spectra-scenario: plugin-binary-install / The server needs a second file / file put there at the last moment
    def test_file_put_there_at_the_last_moment(self):
        """After the wrapper looked for the file and before it puts its own there."""
        for kind, command in (('file', 'printf "of another program" >"$HOME/bin/mlx.metallib"'), ('directory', 'mkdir "$HOME/bin/mlx.metallib"')):
            with self.subTest(kind=kind):
                self.put('wanted')
                for name in ('link', 'ln', 'mv'):
                    self.tool(name, '#!/bin/sh\n[ -e "$HOME/bin/mlx.metallib" ] || %s\nexec /bin/%s "$@"\n' % (command, name))
                rc, out = self.start(self.PLUGIN)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                self.assertIn('another program put', out)
                self.assertEqual(self.file.read_text() if kind == 'file' else list(self.file.iterdir()), 'of another program' if kind == 'file' else [])
                self.assertEqual(len(list(self.file.parent.iterdir())), 3)

    # spectra-scenario: plugin-binary-install / The server needs a second file / file left by an interrupted download
    def test_file_left_by_an_interrupted_download(self):
        for content in (None, 'of another program'):
            with self.subTest(content=content):
                self.put('wanted', content)
                left, running = (self.home / 'bin' / ('mlx.metallib.download.' + x) for x in ('aaaaaa', 'bbbbbb'))
                left.write_text('part')
                running.write_text('part')
                os.utime(left, (time.time() - 7200,) * 2)
                self.assertEqual(self.start(self.PLUGIN)[0], 0)
                self.assertEqual((left.exists(), running.exists(), self.file.exists()), (False, True, True))

    # spectra-scenario: plugin-binary-install / The server needs a second file / slow or repeated download
    def test_slow_or_repeated_download(self):
        self.put('wanted')
        self.during_the_download('echo "$*" >>"%s"' % (self.root / 'arguments'))
        self.assertIn('installed mlx.metallib', self.start(self.PLUGIN)[1])
        self.assertRegex((self.root / 'arguments').read_text(), r'--connect-timeout 5 --max-time 20 --retry 0\n$')     # curl takes the last of each

    # spectra-scenario: plugin-binary-install / The server needs a second file / old session without the file
    def test_old_session_without_the_file(self):
        self.put('old')
        (self.plugin(self.PLUGIN) / '.orphaned_at').write_text('1766500000000')
        self.assertEqual(self.start(self.PLUGIN)[0], 0)
        self.assertEqual((self.urls(), self.file.exists()), ([], False))


class TwoPrograms(Case):
    """agent-cacher installs the command cacher and the server cacher-mcp, and starts the server."""
    PLUGIN, NAMES = 'agent-cacher', ('cacher', 'cacher-mcp')

    def setUp(self):
        super().setUp()
        self.ran = self.root / 'ran'
        self.release.write_bytes(self.program('2.0.0'))
        self.sha = hashlib.sha256(self.program('2.0.0')).hexdigest()
        self.serve()

    def program(self, version):
        """Like base.program, and writes down under which name it ran."""
        return base.program(version) + ('echo "${0##*/}" >>"%s"\n' % self.ran).encode()

    def start(self, plugin, script=None):
        self.ran.write_text('')
        rc, out = super().start(plugin, script)
        self.assertEqual(self.ran.read_text(), 'cacher-mcp\n' if rc == 0 else '', out)      # the server, never the command
        return rc, out

    def put(self, *names):
        """Version 1.0.0 of these, recorded as 0.0.1, and nothing else in ~/bin. Returns their inodes."""
        shutil.rmtree(self.home / 'bin', ignore_errors=True)
        (self.home / 'bin').mkdir()
        self.log.write_text('')
        for name in names:
            (self.home / 'bin' / name).write_bytes(self.program('1.0.0'))
            (self.home / 'bin' / name).chmod(0o755)
            (self.home / 'bin' / ('.%s.version' % name)).write_text('0.0.1\n')
        return self.inodes()

    def inodes(self):
        return {n: (self.home / 'bin' / n).stat().st_ino for n in self.NAMES if (self.home / 'bin' / n).exists()}

    def state(self):
        """The version and the record of each program that is installed."""
        return {n: (self.version_of(self.home / 'bin' / n), (self.home / 'bin' / ('.%s.version' % n)).read_text().strip())
                for n in self.inodes()}

    def everything(self):
        return sorted(p.name for p in (self.home / 'bin').iterdir())

    # spectra-scenario: plugin-binary-install / A plugin has two programs / both programs are installed and updated
    def test_both_programs_are_installed_and_updated(self):
        want = wanted(self.PLUGIN)
        self.serve(tag='v' + want)
        for names in ((), self.NAMES):
            with self.subTest(installed=names):
                before = self.put(*names)
                rc, out = self.start(self.PLUGIN)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                self.assertEqual(self.state(), {n: ('2.0.0', want) for n in self.NAMES})
                self.assertFalse(set(before.items()) & set(self.inodes().items()))
                self.assertEqual(self.everything(), sorted(['.cacher.version', '.cacher-mcp.version', *self.NAMES]))
                self.assertEqual([u.rsplit('/', 1)[1] for u in self.urls() if not u.endswith('.sha256')],
                                 ['cacher-mcp-arm64-macos', 'cacher-arm64-macos'])
                self.log.write_text('')
                self.assertEqual((self.start(self.PLUGIN), self.urls()), ((0, '2.0.0\n'), []))

    # spectra-scenario: plugin-binary-install / A plugin has two programs / neither program can be downloaded
    def test_neither_program_can_be_downloaded(self):
        for mode, text in (('offline', 'curl: (6)'), ('cut', 'curl: (18)'), ('500', 'HTTP 500'), ('page', 'not a program')):
            for names in ((), ('cacher-mcp',), ('cacher',), self.NAMES):
                with self.subTest(mode=mode, installed=names):
                    self.serve(mode=mode, sha_file=None, page='<html>log in</html>', tag='v' + wanted(self.PLUGIN))
                    before = self.put(*names)
                    rc, out = self.start(self.PLUGIN)
                    self.assertEqual(rc, 0 if 'cacher-mcp' in names else 1, out)
                    self.assertEqual(out.splitlines()[-1] == '1.0.0', 'cacher-mcp' in names, out)
                    for name in self.NAMES:
                        self.assertRegex(out, r'(?m)^%s: %s — .*%s' % (name, 'WARNING' if name in names else 'ERROR',
                                                                       re.escape(text)))
                    self.assertEqual(self.inodes(), before)
                    self.assertEqual(self.state(), {n: ('1.0.0', '0.0.1') for n in names})
                    self.assertEqual(len(self.everything()), 2 * len(names))

    # spectra-scenario: plugin-binary-install / A plugin has two programs / one program cannot be downloaded
    def test_one_program_cannot_be_downloaded(self):
        want = wanted(self.PLUGIN)
        self.serve(tag='v' + want)
        self.tool('other-curl', base.FAKE_CURL)
        for failing in self.NAMES:
            self.tool('curl', '#!/bin/sh\ncase "$*" in */%s-arm64-macos*) echo "curl: (18) cut" >&2; exit 18;; esac\n'
                              'exec other-curl "$@"\n' % failing)
            for names in ((), self.NAMES):
                with self.subTest(failing=failing, installed=names):
                    before = self.put(*names)
                    rc, out = self.start(self.PLUGIN)
                    state = {n: ('2.0.0', want) for n in self.NAMES if n != failing}
                    if names:
                        state[failing] = ('1.0.0', '0.0.1')
                        self.assertEqual(self.inodes()[failing], before[failing])
                    self.assertEqual(self.state(), state)
                    self.assertEqual(rc, 0 if 'cacher-mcp' in state else 1, out)
                    if rc == 0:
                        self.assertEqual(out.splitlines()[-1], state['cacher-mcp'][0], out)
                    self.assertRegex(out, r'(?m)^%s: (WARNING|ERROR) — .*curl: \(18\)' % failing)

    # spectra-scenario: plugin-binary-install / A plugin has two programs / server installed elsewhere
    def test_server_installed_elsewhere(self):
        want = wanted(self.PLUGIN)
        for where in ('.local/bin', 'Developer/agent-cacher/.build/release', 'Developer/agent-cacher/.build/debug'):
            for mode in ('ok', 'offline'):
                with self.subTest(where=where, mode=mode):
                    self.serve(mode=mode, tag='v' + want)
                    self.put()
                    other = self.home / where / 'cacher-mcp'
                    other.parent.mkdir(parents=True)
                    other.write_bytes(self.program('1.0.0'))
                    other.chmod(0o755)
                    rc, out = self.start(self.PLUGIN)
                    self.assertEqual((rc, out.splitlines()[-1]), (0, '1.0.0'), out)
                    self.assertEqual(self.state(), {'cacher': ('2.0.0', want)} if mode == 'ok' else {})
                    self.assertNotIn('cacher-mcp-arm64-macos', self.log.read_text())
                    other.unlink()
                    other.parent.rmdir()

    def begin(self):
        """Start the wrapper and return while it can still run. What it starts gets the process group of the wrapper."""
        self.ran.write_text('')
        p = subprocess.Popen(['/bin/bash', str(self.plugin(self.PLUGIN) / 'bin' / wrapper(self.PLUGIN).name)], cwd=self.cwd,
                             env=self.environment(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, encoding='utf-8', start_new_session=True)
        self.addCleanup(p.stderr.close)
        self.addCleanup(p.stdout.close)
        return p

    def wait_for(self, what, reason):
        end = time.time() + 30
        while not what():
            self.assertLess(time.time(), end, reason)
            time.sleep(0.05)

    def asked(self):
        """How often the file of `cacher` was requested."""
        return [u.rsplit('/', 1)[1] for u in self.urls()].count('cacher-arm64-macos')

    def server_only(self, *names):
        """The server in the wanted version, and version 1.0.0 of the command when it is named."""
        before = self.put('cacher-mcp', *names)
        (self.home / 'bin' / '.cacher-mcp.version').write_text(wanted(self.PLUGIN) + '\n')
        return before

    def hold_downloads(self):
        """A download of `cacher` that waits for the file it returns, for at most 40 seconds."""
        go = self.root / 'go'
        self.tool('other-curl', base.FAKE_CURL)
        self.tool('curl', '#!/bin/sh\ncase "$*" in */cacher-arm64-macos) echo "${@: -1}" >>"%s"; i=0\n'
                          'while [ ! -e "%s" ] && [ $i -lt 400 ]; do i=$((i+1)); sleep 0.1; done;; esac\n'
                          'exec other-curl "$@"\n' % (self.root / 'held', go))
        return go

    # spectra-scenario: plugin-binary-install / The server does not need the command / server starts during the download
    def test_server_starts_during_the_download(self):
        want = wanted(self.PLUGIN)
        self.serve(tag='v' + want)
        go = self.hold_downloads()
        for names in ((), ('cacher',)):
            with self.subTest(installed=names):
                before = self.server_only(*names)
                p = self.begin()
                # the end of stdout: the server has ended, and nothing else holds the output of the MCP protocol
                self.assertEqual((p.stdout.read(), p.wait(timeout=60)), ('1.0.0\n', 0))
                self.assertEqual(self.ran.read_text(), 'cacher-mcp\n')
                self.assertEqual(self.inodes(), before)             # the download still waits
                go.touch()
                self.assertIn('cacher: installed v' + want, p.stderr.read())
                self.assertEqual(self.state(), {'cacher': ('2.0.0', want), 'cacher-mcp': ('1.0.0', want)})
                self.assertEqual(len(self.everything()), 4)
                go.unlink()

    # spectra-scenario: plugin-binary-install / The server does not need the command / two sessions start together
    def test_two_sessions_start_together(self):
        want = wanted(self.PLUGIN)
        self.serve(tag='v' + want)
        go = self.hold_downloads()
        self.server_only()
        first = self.begin()
        self.wait_for((self.root / 'held').exists, 'the download did not start')
        second = self.begin()
        self.assertEqual((second.stdout.read(), second.wait(timeout=60)), ('1.0.0\n', 0))
        self.assertIn('cacher: another session is checking or installing it', second.stderr.read())
        self.assertFalse((self.home / 'bin' / 'cacher').exists())
        go.touch()
        self.assertIn('cacher: installed v' + want, first.stderr.read())
        first.wait(timeout=60)
        self.assertEqual((self.asked(), self.state()['cacher']), (1, ('2.0.0', want)))
        self.log.write_text('')
        self.assertEqual((self.start(self.PLUGIN), self.urls()), ((0, '1.0.0\n'), []))         # and no lock is left

    # spectra-scenario: plugin-binary-install / The server does not need the command / directory that cannot be locked
    def test_directory_that_cannot_be_locked(self):
        want = wanted(self.PLUGIN)
        self.serve(tag='v' + want)
        self.server_only()
        self.tool('perl', '#!/bin/sh\nexit 2\n')
        p = self.begin()
        self.assertEqual((p.stdout.read(), p.wait(timeout=60)), ('1.0.0\n', 0))
        self.assertIn('cacher: installed v' + want, p.stderr.read())
        self.assertEqual(self.state()['cacher'], ('2.0.0', want))

    # spectra-scenario: plugin-binary-install / The server does not need the command / session ends during the download
    def test_session_ends_during_the_download(self):
        want = wanted(self.PLUGIN)
        for sig in (signal.SIGHUP, signal.SIGTERM, signal.SIGKILL):
            with self.subTest(signal=sig.name):
                before = self.server_only('cacher')
                self.serve(mode='stall', tag='v' + want)
                p = self.begin()
                self.assertEqual((p.stdout.read(), p.wait(timeout=60)), ('1.0.0\n', 0))
                parts = lambda: [f for f in (self.home / 'bin').iterdir() if '.download.' in f.name]
                self.wait_for(lambda: any(f.stat().st_size for f in parts()), 'the download did not start')
                os.killpg(p.pid, sig)
                p.stderr.read()                                     # until nothing runs any more
                self.assertEqual(self.inodes(), before)
                self.assertEqual(self.state()['cacher'], ('1.0.0', '0.0.1'))
                self.assertEqual(len(parts()), sig == signal.SIGKILL)       # which no program can answer
                self.serve(tag='v' + want)
                self.start(self.PLUGIN)
                self.assertEqual(self.state()['cacher'], ('2.0.0', want))

    # spectra-scenario: plugin-binary-install / A plugin has two programs / old session with two programs
    def test_old_session_with_two_programs(self):
        self.serve(tag='v' + wanted(self.PLUGIN))
        (self.plugin(self.PLUGIN) / '.orphaned_at').write_text('1766500000000')
        before = self.put(*self.NAMES)
        rc, out = self.start(self.PLUGIN)
        self.assertEqual((rc, out.splitlines()[-1], self.urls(), self.inodes()), (0, '1.0.0', [], before), out)
        self.assertEqual(out.count('no longer the installed one'), 2)
        self.put()                          # what is missing is installed in an old session too
        rc, out = self.start(self.PLUGIN)
        self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
        self.assertEqual(self.state(), {n: ('2.0.0', wanted(self.PLUGIN)) for n in self.NAMES})


class LocalServer(Case):
    """The real curl, and a server on this machine in place of github.com."""
    PLUGIN = 'che-svg-mcp'
    SETTINGS = ('', 'fail', 'fail-with-body', 'no-clobber', 'verbose', 'remote-time',
                'fail-with-body\nno-clobber\nverbose\nremote-time')

    def setUp(self):
        super().setUp()
        self.curl, shasum = shutil.which('curl'), shutil.which('shasum')
        test = self

        class Server(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                asset = '/releases/download/v99.0.0/' + WRAPPERS[test.PLUGIN]
                body, status = b'an error page', 404
                if test.login_page:                 # a network that answers every request itself
                    body, status = b'<!DOCTYPE html>\n<html>log in</html>\n', 200
                elif self.path.endswith('/releases/latest'):
                    return self.redirect(test.address + '/New/repo/releases/tag/v99.0.0')
                # GitHub answers with a redirect before it sends the file, and so does this server
                for known in (asset, asset + '.sha256', '/releases/expanded_assets/v99.0.0'):
                    if test.login_page or not self.path.endswith(known):
                        continue
                    if not self.path.startswith('/moved/'):
                        return self.redirect('/moved' + known)
                    if self.path.endswith(asset) and test.has_binary:
                        body, status = test.release.read_bytes(), 200
                    elif self.path.endswith('.sha256') and test.sha_file:
                        body, status = test.published.encode(), 200
                    elif '/expanded_assets/' in self.path and not test.sha_file:
                        body, status = base.page([(WRAPPERS[test.PLUGIN], test.published)], 'v99.0.0').encode(), 200
                self.send_response(status)
                self.send_header('Content-Length', str(len(body)))
                self.send_header('Last-Modified', 'Wed, 01 Jan 2020 00:00:00 GMT')
                self.end_headers()
                if self.command == 'GET':
                    self.wfile.write(body)
            do_HEAD = do_GET

            def redirect(self, to):
                self.send_response(302)
                self.send_header('Location', to)
                self.send_header('Content-Length', '0')
                self.end_headers()

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Server)
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.shutdown)
        self.address = 'http://127.0.0.1:%d' % self.server.server_port
        self.age = self.root / 'age'
        self.sha_file = self.has_binary = True
        self.login_page = False
        self.tool('shasum', '#!/usr/bin/env python3\nimport os, sys, time\n'
                            'open(%r, "w").write(str(time.time() - os.fstat(0).st_mtime))\n'
                            'os.execv(%r, [%r] + sys.argv[1:])\n' % (str(self.age), shasum, shasum))

    def environment(self):
        kept = {k: v for k, v in super().environment().items()
                if k not in ('CURL_HOME', 'XDG_CONFIG_HOME') and not k.lower().endswith('_proxy')}
        return dict(kept, no_proxy='*')

    def configure(self, setting, address):
        """Skips a setting that this curl does not know."""
        for option in [line for line in setting.splitlines() if '=' not in line]:
            if subprocess.run([self.curl, '-q', '--' + option, '--version'], capture_output=True).returncode:
                self.skipTest('this curl has no --' + option)
        (self.home / '.curlrc').write_text(setting + '\n')
        # In the headers that a script reads (-I) the server has the name of github.com again
        self.tool('curl', '#!/usr/bin/env python3\nimport os, re, subprocess, sys\nsite, here, curl = %r, %r, %r\n'
                          'args = [curl] + [a.replace(site, here) for a in sys.argv[1:]]\n'
                          'if not any(re.fullmatch("-[A-Za-z]*I[A-Za-z]*", a) for a in args): os.execv(curl, args)\n'
                          'p = subprocess.run(args, stdout=subprocess.PIPE)\n'
                          'sys.stdout.buffer.write(p.stdout.replace(here.encode(), site.encode()))\nsys.exit(p.returncode)\n'
                          % ('https://github.com', address, self.curl))
        self.prepare(self.PLUGIN, False)


class Curlrc(LocalServer):
    """One wrapper stands for all: `Copies` checks that the functions are the same."""

    # spectra-scenario: plugin-binary-install / The user has settings for curl / settings in curlrc
    def test_settings_in_curlrc(self):
        both = [self.path(self.PLUGIN).name, self.sidecar(self.PLUGIN).name]
        for setting in self.SETTINGS:
            with self.subTest(setting=setting):
                self.published = self.sha
                self.configure(setting, self.address)
                rc, out = self.start(self.PLUGIN)
                self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                self.assertRegex(out, r'installed the latest release, v99\.0\.0 \(v\S+ does not have the file\)\n')
                self.assertEqual(self.files(self.PLUGIN), sorted(both))
                self.assertLess(float(self.age.read_text()), 600)

                self.published = '0' * 64
                self.configure(setting, self.address)
                rc, out = self.start(self.PLUGIN)
                self.assertEqual((rc, self.files(self.PLUGIN)), (1, []), out)
                self.assertRegex(out, 'does not match its published SHA-256 .*got ' + self.sha)

                self.configure(setting, 'http://127.0.0.1:1')
                rc, out = self.start(self.PLUGIN)
                self.assertEqual((rc, self.files(self.PLUGIN)), (1, []), out)
                self.assertRegex(out, r'ERROR — the download failed: curl: \(7\)')

    # spectra-scenario: plugin-binary-install / The files of a release are behind a redirect / real curl follows each redirect
    def test_real_curl_follows_each_redirect(self):
        for self.sha_file in (True, False):
            for self.published in (self.sha, '0' * 64):
                with self.subTest(sha_file=self.sha_file, published=self.published):
                    self.configure('', self.address)
                    rc, out = self.start(self.PLUGIN)
                    if self.published == self.sha:
                        self.assertEqual((rc, out.splitlines()[-1]), (0, '2.0.0'), out)
                        self.assertNotIn('not checked', out)
                    else:
                        self.assertEqual(rc, 1, out)
                        self.assertIn('does not match its published SHA-256', out)


    # spectra-scenario: plugin-binary-install / The network answers with a page of its own / page for the real curl
    def test_page_for_the_real_curl(self):
        for everywhere in (True, False):            # or only in place of the file of the latest release
            with self.subTest(everywhere=everywhere):
                self.login_page, self.sha_file, self.published = everywhere, True, ''
                self.release.write_bytes(b'<!DOCTYPE html>\n<html>log in</html>\n')
                self.configure('', self.address)
                rc, out = self.start(self.PLUGIN)
                self.assertEqual((rc, self.files(self.PLUGIN)), (1, []), out)
                self.assertIn('not a program', out)


class HookCurlrc(LocalServer):
    """One hook stands for all: test_five_identical_copies checks that the functions are the same."""
    PLUGIN = 'che-apple-notes-mcp'

    # spectra-scenario: plugin-binary-install / The user has settings for the curl of a printed command / hook settings in curlrc
    def test_hook_settings_in_curlrc(self):
        for setting in self.SETTINGS:
            for case in ('checked', 'only on the page', 'not published', 'wrong checksum', 'no binary', 'offline'):
                with self.subTest(setting=setting, case=case):
                    self.published = {'not published': '', 'wrong checksum': '0' * 64}.get(case, self.sha)
                    self.sha_file = case != 'only on the page'
                    self.has_binary = case != 'no binary'
                    if case == 'no binary':
                        self.published = ''
                    self.configure(setting, self.address)
                    self.install_old(self.PLUGIN)
                    said = self.hook(self.PLUGIN)
                    self.assertEqual('not checked' in said, self.published == '', said)
                    if case == 'offline':
                        self.configure(setting, 'http://127.0.0.1:1')
                    for shell in base.SHELLS:
                        path = self.install_old(self.PLUGIN)
                        inode = path.stat().st_ino
                        rc, out = self.run_(shell + [self.command(said)])
                        if case in ('checked', 'only on the page', 'not published'):
                            self.assertEqual((rc, self.version_of(path)), (0, '2.0.0'), out)
                            self.assert_only_file(path)
                        else:
                            self.assertNotEqual(rc, 0, out)
                            self.assertIn({'wrong checksum': 'FAILED', 'no binary': '404', 'offline': 'curl: (7)'}[case], out)
                            self.assert_untouched(path, inode)

    # spectra-scenario: plugin-binary-install / The user has settings for the curl of a printed command / settings that write to standard output
    def test_settings_that_write_to_standard_output(self):
        for setting in ('dump-header = "-"', 'trace-ascii = "-"', 'stderr = "-"', 'verbose\nstderr = "-"',
                        'cookie-jar = "-"', 'libcurl = "-"'):
            for case in ('ok', 'no binary', 'offline'):
                self.has_binary = case != 'no binary'
                self.published = self.sha if self.has_binary else ''
                self.configure(setting, self.address)
                self.install_old(self.PLUGIN)
                said = self.hook(self.PLUGIN)
                if case == 'offline':
                    self.configure(setting, 'http://127.0.0.1:1')
                for shell in base.SHELLS:
                    with self.subTest(setting=setting, case=case, shell=shell[0]):
                        path = self.install_old(self.PLUGIN)
                        inode = path.stat().st_ino
                        rc, out = self.run_(shell + [self.command(said)])
                        if case == 'ok':
                            self.assertEqual((rc, self.version_of(path)), (0, '2.0.0'), out)
                            self.assert_only_file(path)
                        else:
                            self.assertNotEqual(rc, 0, out)
                            self.assertIn('the download failed: ', out)
                            self.assertIn({'no binary': 'HTTP 404\n', 'offline': 'curl: (7)'}[case], out)
                            self.assert_untouched(path, inode)


class Copies(Case):
    # spectra-scenario: plugin-binary-install / One wrapper is changed alone / nine identical copies
    def test_nine_identical_copies(self):
        copies = {}
        for plugin in WRAPPERS:
            found = BLOCK.findall(wrapper(plugin).read_text())
            self.assertEqual(len(found), 1, plugin)
            copies[plugin] = found[0]
        self.assertEqual(len(set(copies.values())), 1, 'the install functions differ between the wrappers')


if __name__ == '__main__':
    unittest.main()
