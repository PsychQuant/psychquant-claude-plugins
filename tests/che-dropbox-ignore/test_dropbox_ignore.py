"""The program `dropbox-ignore` marks only what the user chose (#264). It needs a Mac.

Every test has a temporary home folder. No test touches a real Dropbox folder.

Run: python3 tests/che-dropbox-ignore/test_dropbox_ignore.py
"""
import ctypes
import hashlib
import json
import os
import random
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / 'plugins/che-dropbox-ignore'
PROGRAM = PLUGIN / 'bin/dropbox-ignore'
OLD, NEW = 'com.dropbox.ignored', 'com.apple.fileprovider.ignore#P'
AGAIN = ('node_modules', '.build', '.next', '.nuxt', '.cache', '__pycache__', '.venv', '.tox', '.gradle', '.dart_tool',
         '.pub-cache')
ONLY_COPY = ('.git', '.swiftpm', 'dist', 'target', 'Pods', 'venv', 'xcuserdata', 'App.xcodeproj', 'App.xcworkspace',
             'App.dSYM')
GROUPS = {'again': 'Usually made again by a tool', 'only': 'Might be the only copy', 'marked': 'Already marked',
          'unread': 'Could not read'}
NOFOLLOW = 1
libc = ctypes.CDLL(None, use_errno=True)
libc.getxattr.restype = libc.listxattr.restype = ctypes.c_ssize_t


def attributes(path):
    """{name: value} of the path itself, not of what a link names."""
    path = os.fsencode(path)
    names = ctypes.create_string_buffer(4096)
    size = libc.listxattr(path, names, ctypes.c_size_t(4096), NOFOLLOW)
    found = {}
    for name in names.raw[:max(size, 0)].split(b'\0')[:-1]:
        value = ctypes.create_string_buffer(4096)
        size = libc.getxattr(path, name, value, ctypes.c_size_t(4096), 0, NOFOLLOW)
        found[name.decode()] = value.raw[:max(size, 0)]
    return found


def marks(path):
    return {name: value for name, value in attributes(path).items() if name in (OLD, NEW)}


def set_mark(path, name=OLD, value='1'):
    subprocess.run(['/usr/bin/xattr', '-w', name, value, str(path)], check=True)


def words(text, shell='/bin/zsh'):
    """The words that a shell reads in the text."""
    out = subprocess.run([shell, '-c', f'printf "%s\\0" {text}\n'], capture_output=True, check=True).stdout
    return [os.fsdecode(word) for word in out.split(b'\0')[:-1]]


class DropboxIgnore(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / 'home'
        self.dropbox = self.home / 'Dropbox'
        self.project = self.dropbox / 'proj'
        self.project.mkdir(parents=True)

    def run_program(self, *args, cwd=None):
        return subprocess.run([str(PROGRAM), *map(str, args)], cwd=cwd or self.project, text=True, capture_output=True,
                              env={'HOME': str(self.home), 'PATH': '/usr/bin:/bin', 'LANG': 'en_US.UTF-8'})

    def folders(self, *names, base=None):
        made = [(base or self.project) / name for name in names]
        for one in made:
            one.mkdir(parents=True, exist_ok=True)
        return made if len(made) > 1 else made[0]

    def snapshot(self):
        return {path: attributes(path) for path in [self.home, *self.home.rglob('*')]}

    def listed(self, output):
        """{group: {path: what is beside it}} of a preview."""
        groups, group = {name: {} for name in GROUPS}, None
        for line in output.splitlines():
            if not line.startswith(' '):
                group = next((name for name, title in GROUPS.items() if line.startswith(title)), None)
            elif group and line.startswith('      '):                  # below its path
                groups[group][path] = line.strip()
            elif group:
                self.assertEqual(words(line), words(line, '/bin/bash'))
                path, = words(line)                                     # a line of its own
                self.assertFalse([path for found in groups.values() if path in found], 'listed twice')
                groups[group][path] = ''
        return groups

    def names(self, group):
        return sorted(os.path.relpath(path, self.project) for path in group)

    # spectra-scenario: dropbox-ignore / The program runs without mark / a project with build output
    def test_nothing_is_marked_without_mark(self):
        self.folders('.git', 'App.xcodeproj', 'dist', 'target', 'sub/node_modules')
        before = self.snapshot()
        for args, code in (((), 0), (('preview',), 0), (('preview', self.project), 0), ((self.project,), 64), (('.',), 64),
                           (('--help',), 64), (('preview', '.', '.'), 64), (('mark',), 64), (('marks', self.project), 64)):
            with self.subTest(args=args):
                self.assertEqual(self.run_program(*args).returncode, code)
                self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.run_program().stdout, self.run_program('preview').stdout)

    # spectra-scenario: dropbox-ignore / The program runs without mark / files of the plugin
    def test_the_plugin_has_no_hook(self):
        self.assertEqual([str(path) for path in PLUGIN.rglob('*') if 'hooks' in path.relative_to(PLUGIN).parts], [])
        self.assertNotIn('hooks', json.loads((PLUGIN / '.claude-plugin/plugin.json').read_text()))

    # spectra-scenario: dropbox-ignore / A project has paths of both kinds / the groups
    def test_the_groups_of_the_preview(self):
        self.folders(*AGAIN, *ONLY_COPY, 'web/build', 'c/build', 'alone/build', 'src', 'Dist', 'dist/node_modules',
                     'node_modules/a/node_modules', '.git/target')
        (self.project / 'web/package.json').touch()
        (self.project / 'c/CMakeLists.txt').touch()
        for name in ('a.profraw', 'sub.profdata', 'b.txt', 'src/target', 'x.profraw.bak', 'thesis.docx'):
            (self.project / name).touch()
        os.link(self.project / 'thesis.docx', self.project / 'thesis.profraw')          # a mark would be on both names
        self.folders('links')
        (self.project / 'links/node_modules').symlink_to(self.project / 'src')
        (self.project / 'links/x.profraw').symlink_to(self.project / 'b.txt')
        result = self.run_program('preview')
        self.assertEqual((result.returncode, result.stderr), (0, ''))
        groups = self.listed(result.stdout)
        self.assertEqual(self.names(groups['again']), sorted((*AGAIN, 'a.profraw', 'sub.profdata')))
        self.assertEqual(self.names(groups['only']), sorted((*ONLY_COPY, 'web/build', 'c/build')))
        self.assertEqual((groups['marked'], groups['unread']), ({}, {}))
        self.assertNotIn('', groups['only'].values())
        for text in ('Nothing was changed', 'not selected', 'deletes', 'other devices', 'move into a marked folder', 'only online', 'not tested', f'xattr -d {OLD} ',
                     f"xattr -d '{NEW}' "):
            self.assertIn(text, result.stdout)

    # spectra-scenario: dropbox-ignore / A project has paths of both kinds / a path that is marked
    def test_a_marked_path_is_in_its_own_group(self):
        a, b, c = self.folders('a/node_modules', 'b/dist', 'c/node_modules')
        set_mark(a)
        set_mark(b, NEW)
        groups = self.listed(self.run_program('preview').stdout)
        self.assertEqual(groups['marked'], {str(a): OLD, str(b): NEW})
        self.assertEqual((list(groups['again']), groups['only']), ([str(c)], {}))

    # spectra-scenario: dropbox-ignore / A project has paths of both kinds / the folder itself
    def test_the_folder_itself_and_those_around_it(self):
        inner, plain = self.folders('dist/a/node_modules', 'node_modules')
        dist = self.project / 'dist'
        for folder, group in ((plain, 'again'), (dist, 'only')):
            self.assertIn(str(folder), self.listed(self.run_program('preview', folder).stdout)[group])
        groups = self.listed(self.run_program('preview', dist / 'a').stdout)
        self.assertEqual((groups['again'], list(groups['only'])), ({}, [str(inner)]))       # inside one that can be the only copy
        self.assertEqual((self.run_program('mark', inner).returncode, marks(inner)), (1, {}))
        set_mark(dist)
        for folder in (dist, dist / 'a', inner):
            self.assertEqual(list(self.listed(self.run_program('preview', folder).stdout)['marked']), [str(dist)])

    # spectra-scenario: dropbox-ignore / A project has paths of both kinds / marked folders with other names
    def test_a_marked_folder_with_another_name(self):
        inner = self.folders('node_modules')
        for folder in (self.project, self.dropbox):
            set_mark(folder)
        for folder, found in ((self.dropbox, [self.dropbox]), (self.project, [self.dropbox, self.project]), (inner, [self.dropbox, self.project])):
            with self.subTest(folder=folder):
                self.assertEqual(sorted(self.listed(self.run_program('preview', folder).stdout)['marked']), sorted(map(str, found)))
        cloud = self.home / 'Library/CloudStorage/Dropbox'              # both places lead to one folder
        cloud.parent.mkdir(parents=True)
        self.dropbox.rename(cloud)
        self.dropbox.symlink_to(cloud)
        project = cloud / self.project.relative_to(self.dropbox)
        self.assertEqual(sorted(self.listed(self.run_program('preview', project, cwd='/').stdout)['marked']), sorted([str(cloud), str(project)]))
        self.dropbox.unlink()                                           # one place leads to a folder in the other
        cloud.rename(self.dropbox)
        cloud.symlink_to(self.project)
        for folder, found in ((self.project, [self.dropbox, self.project]), (inner, [self.dropbox, self.project])):
            self.assertEqual(sorted(self.listed(self.run_program('preview', folder, cwd='/').stdout)['marked']), sorted(map(str, found)))

    # spectra-scenario: dropbox-ignore / A project has paths of both kinds / names that a shell changes
    def test_a_listed_path_is_one_word_for_a_shell(self):
        made = self.folders(*(f'{name}/node_modules' for name in (
            'a b', "it's", '$(touch x)', '`id`', 'line\nbreak', 'tab\there', 'esc\x1b[31m', 'c1\u009b', "\\'\n", '中文', '-n', '!!',
            # one Character for Swift, but two for a shell
            "q'\ufe0f;touch RAN;'", "q'\u0301;touch RAN;: '", "q'\U0001f3fd$(touch RAN)'", 'x\u0d4e', "\u0d4e'; touch RAN; '")))
        self.check_names(made)

    # spectra-scenario: dropbox-ignore / A project has paths of both kinds / random names
    def test_random_names(self):
        seed = 264
        pick = random.Random(seed)
        parts = ("'", '"', '\\', '$', '(', ')', '`', ';', ' ', '\n', '\t', '\r', '\x1b', '\x7f', '\u0085', '\u2028', '\u0301', '\ufe0f',
                 '\u0d4e', '\U0001f3fd', '\u200d', '\u202e', '-', '~', '!', '#', '*', '&', '|', '>', 'a', 'n', '0', '王', 'touch RAN')
        made = self.folders(*(f'{number}{"".join(pick.choices(parts, k=pick.randint(1, 12)))}/node_modules' for number in range(300)))
        with self.subTest(seed=seed):
            self.check_names(made)

    def check_names(self, made):
        """The preview and the commands to undo a mark name exactly these paths, for each shell."""
        result = self.run_program('preview')
        lines = [line for line in result.stdout.splitlines() if line.startswith("  '") or line.startswith("  $'")]
        undo = self.run_program('mark', *map(str, made)).stdout.partition('To undo')[2].splitlines()[1:]
        self.assertEqual([marks(path) for path in made], [{OLD: b'1'}] * len(made))
        self.assertNotRegex(''.join(lines + undo), '[\x00-\x1f\x7f-\x9f\u2028\u2029\u202e\u200d]')
        for shell in ('/bin/zsh', '/bin/bash', '/bin/sh'):
            self.assertEqual(sorted(words(' '.join(lines), shell)), sorted(map(str, made)))
            self.assertEqual(sorted(words(' '.join(undo), shell)), sorted([*map(str, made), *['xattr', '-d', OLD] * len(made)]))
        self.assertEqual([path for path in self.home.rglob('RAN')] + [path for path in Path('.').glob('RAN')], [])

    # spectra-scenario: dropbox-ignore / A project has paths of both kinds / a folder that cannot be read
    def test_a_folder_that_cannot_be_read_is_named(self):
        closed, no_entry, open_one = self.folders('closed', 'no entry', 'open/node_modules')
        self.folders('no entry/node_modules')
        for folder, mode in ((closed, 0), (no_entry, 0o600)):
            folder.chmod(mode)
            self.addCleanup(folder.chmod, 0o700)
        result = self.run_program('preview')
        self.assertIn('in what could be read', self.run_program('preview', no_entry).stdout)
        groups = self.listed(result.stdout)
        self.assertEqual((result.returncode, list(groups['unread'])), (1, [str(closed), str(no_entry)]))
        self.assertEqual(list(groups['again']), [str(open_one)])

    # spectra-scenario: dropbox-ignore / A project has paths of both kinds / a path that is too long
    def test_a_path_that_is_too_long_is_named(self):
        subprocess.run(['/bin/bash', '-c', 'for n in {1..6}; do mkdir "$1" && cd "$1" || exit; done; mkdir node_modules', 'bash', 'd' * 200],
                       cwd=self.project, check=True)
        self.addCleanup(subprocess.run, ['/bin/rm', '-r', str(self.project / ('d' * 200))])
        result = self.run_program('preview')
        self.assertEqual((result.returncode, len(self.listed(result.stdout)['unread'])), (1, 1))

    # spectra-scenario: dropbox-ignore / The folder is not in Dropbox / outside
    def test_a_folder_outside_is_refused(self):
        self.folders('other/node_modules', 'Dropbox2/node_modules', base=self.home)
        (self.dropbox / 'link').symlink_to(self.home / 'other')
        (self.project / 'file').touch()
        for path in (self.home, self.home / 'other', self.home / 'Dropbox2', self.dropbox / 'link', self.dropbox / 'no',
                     self.project / 'file'):
            with self.subTest(path=path):
                result = self.run_program('preview', path)
                self.assertEqual((result.returncode, result.stdout), (1, ''))
                self.assertIn(path.name, result.stderr)

    # spectra-scenario: dropbox-ignore / The user chose some of the paths / one of two
    def test_only_the_path_in_the_argument_is_marked(self):
        a, b = self.folders('a/node_modules', 'b/node_modules')
        before = self.snapshot()
        result = self.run_program('mark', a)
        self.assertEqual((result.returncode, result.stderr, marks(a)), (0, '', {OLD: b'1'}))
        after = self.snapshot()
        self.assertEqual({path for path in before if before[path] != after[path]}, {a})
        self.assertIn(f"xattr -d {OLD} '{a}'", result.stdout)
        self.assertNotIn(str(b), result.stdout)

    # spectra-scenario: dropbox-ignore / The user chose some of the paths / a value that is there
    def test_a_value_that_is_there_stays(self):
        path = self.folders('node_modules')
        set_mark(path, value='x')
        result = self.run_program('mark', path)
        self.assertEqual((result.returncode, marks(path)), (0, {OLD: b'x'}))
        self.assertIn('before', result.stdout)
        self.assertNotIn('xattr -d', result.stdout)

    # spectra-scenario: dropbox-ignore / One of the paths must not be marked / paths that fail
    def test_one_path_that_fails_stops_all(self):
        good = self.folders('good/node_modules')
        self.folders('.git/a/node_modules', 'dist', 'App.xcodeproj', 'src', 'build', 'real/node_modules')
        self.folders('other/node_modules', base=self.home)
        (self.project / 'text.txt').touch()
        (self.project / 'x.profraw').symlink_to(self.project / 'text.txt')
        self.folders('l')
        (self.project / 'l/node_modules').symlink_to(self.project / 'real/node_modules')
        (self.project / 'out').symlink_to(self.home / 'other')
        (self.dropbox / 'in').symlink_to(self.project)
        os.link(self.project / 'text.txt', self.project / 'hard.profraw')
        project, dropbox, home = str(self.project), str(self.dropbox), str(self.home)
        bad = [f'{project}/{name}' for name in ('.git', 'dist', 'App.xcodeproj', 'src', 'build', 'text.txt', 'x.profraw', 'hard.profraw',
                                                'l/node_modules', 'l/node_modules/', 'l/node_modules/.', 'out/node_modules', 'no/node_modules',
                                                'real/node_modules/', 'real//node_modules', 'l/../real/node_modules', '.git/a/node_modules')]
        bad += ['real/node_modules', dropbox, f'{home}/other/node_modules', f'{dropbox}/in/real/node_modules', '']
        before = self.snapshot()
        self.assertEqual(self.run_program('mark', good, *bad).stderr.count('\n'), len(bad) + 1)       # each one that fails
        for one in bad:
            for args in ((good, one), (one, good)):
                with self.subTest(args=args):
                    result = self.run_program('mark', *args)
                    self.assertEqual((result.returncode, result.stdout), (1, ''))
                    self.assertIn(f"'{one}'", result.stderr)
                    self.assertNotIn(str(good), result.stderr)
                    self.assertEqual(self.snapshot(), before)
        with_flag = [one for one in bad if not one.startswith(tuple(f'{project}/{name}' for name in ('.git', 'dist', 'App.xcodeproj')))]
        self.assertEqual(len(with_flag), len(bad) - 4)
        for one in with_flag:                                           # the flag lets the only copy pass, and nothing else
            with self.subTest(one=one):
                self.assertEqual(self.run_program('mark', '--only-copy-ok', good, one).returncode, 1)
                self.assertEqual(self.snapshot(), before)

    # spectra-scenario: dropbox-ignore / One of the paths must not be marked / the user agreed to the only copy
    def test_the_only_copy_needs_the_flag(self):
        git, modules = self.folders('.git', 'node_modules')
        self.assertEqual(self.run_program('mark', git, '--only-copy-ok').returncode, 1)
        self.assertEqual(marks(git), {})
        self.assertEqual(self.run_program('mark', '--only-copy-ok').returncode, 64)
        self.assertEqual(self.run_program('mark', '--only-copy-ok', git, modules).returncode, 0)
        self.assertEqual([marks(git), marks(modules)], [{OLD: b'1'}] * 2)

    # spectra-scenario: dropbox-ignore / One of the paths must not be marked / a path that cannot be written
    def test_the_others_are_marked_when_one_cannot_be(self):
        closed, other = self.folders('a/node_modules', 'b/node_modules')
        closed.chmod(0o500)
        self.addCleanup(closed.chmod, 0o700)
        result = self.run_program('mark', closed, other)
        self.assertEqual((result.returncode, marks(closed), marks(other)), (1, {}, {OLD: b'1'}))
        self.assertIn(str(closed), result.stderr)
        self.assertIn(str(other), result.stdout)
        self.assertNotIn(str(closed), result.stdout)

    # spectra-scenario: dropbox-ignore / Dropbox is in one of its two places / both places
    def test_the_attribute_follows_the_place(self):
        cloud = self.home / 'Library/CloudStorage/Dropbox'
        plain, provider = self.folders('Dropbox/a/node_modules', 'Library/CloudStorage/Dropbox/a/node_modules', base=self.home)
        self.assertEqual(self.run_program('mark', plain, provider).returncode, 0)
        self.assertEqual((marks(plain), marks(provider)), ({OLD: b'1'}, {NEW: b'1'}))
        self.dropbox.rename(self.home / 'before')
        self.dropbox.symlink_to(cloud)
        self.folders('b/node_modules', base=self.dropbox)
        linked = cloud / 'b/node_modules'
        self.assertIn(f"  '{linked}'\n", self.run_program('preview', self.dropbox, cwd='/').stdout)
        result = self.run_program('mark', linked, cwd='/')
        self.assertEqual((result.returncode, marks(linked)), (0, {NEW: b'1'}))
        self.assertIn(f"xattr -d '{NEW}' ", result.stdout)
        self.assertIn('not tested', result.stdout)
        listed = self.listed(self.run_program('preview', self.dropbox, cwd='/').stdout)
        self.assertEqual(sorted(listed['marked']), [str(cloud / 'a/node_modules'), str(cloud / 'b/node_modules')])
        cloud.rename(self.home / 'disk')                                # the folder is on another disk
        cloud.symlink_to(self.home / 'disk')
        moved = self.folders('c/node_modules', base=self.home / 'disk')
        self.assertEqual((self.run_program('mark', moved, cwd='/').returncode, marks(moved)), (0, {NEW: b'1'}))
        cloud.unlink()
        self.dropbox.unlink()
        personal = self.folders('Library/CloudStorage/Dropbox-Personal/node_modules', base=self.home)
        self.dropbox.symlink_to(personal.parent)
        self.assertEqual((self.run_program('mark', personal, cwd='/').returncode, marks(personal)), (0, {NEW: b'1'}))

    # spectra-scenario: dropbox-ignore / Dropbox is in one of its two places / an old mark on File Provider
    def test_an_old_mark_on_file_provider(self):
        path = self.folders('Library/CloudStorage/Dropbox/node_modules', base=self.home)
        plain = self.folders('node_modules')
        set_mark(path)
        set_mark(plain)
        self.assertIn('not known', self.run_program('preview', path.parent).stdout)
        self.assertNotIn('not known', self.run_program('preview', plain.parent).stdout)
        self.assertEqual(self.run_program('mark', path).returncode, 0)
        self.assertEqual(marks(path), {OLD: b'1', NEW: b'1'})
        self.assertNotIn('not known', self.run_program('preview', path.parent).stdout)
        cloud, disk = path.parent, self.home / 'disk'                   # the Dropbox folder itself, on another disk
        cloud.rename(disk)
        cloud.symlink_to(disk)
        set_mark(disk)
        self.assertIn('not known', self.run_program('preview', disk).stdout)

    # spectra-scenario: dropbox-ignore / An older version marked a project / a project that version 2.1.0 marked
    def test_the_documents_find_and_remove_old_marks(self):
        for name in ('CHANGELOG.md', 'commands/dropbox-ignore.md'):
            with self.subTest(name=name):
                made = self.folders('Dropbox/p q/.git', 'Dropbox/p q/dist', 'Library/CloudStorage/Dropbox/p/.git',
                                    'Library/CloudStorage/Dropbox/p/dist', base=self.home)
                for path in made:
                    set_mark(path)
                text = (PLUGIN / name).read_text()
                env = {'HOME': str(self.home), 'PATH': '/usr/bin:/bin'}
                find = '\n'.join(re.findall(r'^\s*(/usr/bin/find .*)$', text, re.M))
                found = subprocess.run(['/bin/zsh', '-c', find], capture_output=True, text=True, env=env).stdout.splitlines()
                self.assertEqual(sorted(set(found)), sorted(map(str, made)))
                set_mark(made[0], NEW)
                remove = re.findall(r"^\s*(/usr/bin/xattr -d .*) '?<path>'?$", text, re.M)
                self.assertEqual(len(remove), 2)
                for command in remove:
                    subprocess.run(['/bin/zsh', '-c', f'{command} "$1"', 'zsh', str(made[0])], check=True, env=env)
                self.assertEqual((marks(made[0]), marks(made[1])), ({}, {OLD: b'1'}))
                for one in (*AGAIN, *ONLY_COPY, 'build', '.profraw', '.profdata'):
                    self.assertIn(f'`{one.removeprefix("App")}`', text)

    # spectra-scenario: dropbox-ignore / The source changes / the program in the repository
    def test_the_program_is_built_from_the_source(self):
        self.assertEqual(self.run_program('version').stdout.split()[-1],
                         hashlib.sha256((PLUGIN / 'Sources/main.swift').read_bytes()).hexdigest())
        parts = subprocess.run(['/usr/bin/lipo', '-archs', str(PROGRAM)], capture_output=True, text=True, check=True).stdout
        self.assertEqual(sorted(parts.split()), ['arm64', 'x86_64'])


if __name__ == '__main__':
    unittest.main()
