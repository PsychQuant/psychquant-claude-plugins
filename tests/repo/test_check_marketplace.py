"""The shared check of a marketplace, .github/actions/check-marketplace.

Run: python3 tests/repo/test_check_marketplace.py
"""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[2] / '.github/actions/check-marketplace/check_marketplace.py'
spec = importlib.util.spec_from_file_location('check_marketplace', SCRIPT)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

CLEAN = {'manifest': {'file': '', 'errors': [], 'warnings': []}, 'contents': []}


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.root = self.top / 'marketplace'
        # `claude` itself is not under test: a stand-in prints the report
        self.report = json.loads(json.dumps(CLEAN))
        self.report['manifest']['file'] = str(self.root / check.MANIFEST)
        bin = self.top / 'bin'
        bin.mkdir()
        (bin / 'claude').write_text('#!/bin/sh\ncat "$CLAUDE_REPORT"\n')
        (bin / 'claude').chmod(0o755)
        environment = mock.patch.dict(os.environ, {
            'PATH': f'{bin}{os.pathsep}{os.environ["PATH"]}', 'CLAUDE_REPORT': str(self.top / 'report.json'),
            'GIT_CONFIG_GLOBAL': os.devnull, 'GITHUB_ACTIONS': ''})
        environment.start()
        self.addCleanup(environment.stop)

    def write(self, root, file, content):
        path = root / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content))

    def plugin(self, folder, name, root=None, **manifest):
        self.write(root or self.root, f'{folder}/{check.PLUGIN_MANIFEST}', {'name': name, **manifest})

    def marketplace(self, *plugins, **fields):
        self.write(self.root, check.MANIFEST, {'name': 'm', 'owner': {'name': 'o'}, 'plugins': plugins, **fields})

    def commit(self, root):
        git = ['git', '-c', 'user.name=t', '-c', 'user.email=t@example.com', '-c', 'commit.gpgsign=false']
        if not (root / '.git').exists():
            subprocess.run([*git, 'init', '-q', '-b', 'main', str(root)], check=True)
        subprocess.run([*git, 'add', '-A'], cwd=root, check=True)
        subprocess.run([*git, 'commit', '-qm', 'x', '--allow-empty'], cwd=root, check=True)
        return subprocess.run([*git, 'rev-parse', 'HEAD'], cwd=root, check=True, capture_output=True,
                              text=True).stdout.strip()

    def run_check(self, **options):
        (self.top / 'report.json').write_text(json.dumps(self.report))
        return check.check(self.root, **options)

    def assertProblem(self, text, **options):
        problems, _ = self.run_check(**options)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn(text, problems[0])


class Folders(Case):
    def test_a_correct_marketplace(self):
        self.plugin('plugins/a', 'a', version='1.0.0')
        self.write(self.root, 'plugins/b/skills/s/SKILL.md', 'a plugin does not need a plugin.json')
        self.marketplace({'name': 'a', 'source': './plugins/a', 'version': '1.0.0'}, {'name': 'b', 'source': './plugins/b'})
        self.assertEqual(self.run_check(), ([], []))

    def test_the_folder_is_missing(self):
        self.marketplace({'name': 'a', 'source': './plugins/a'})
        self.assertProblem('there is no folder ./plugins/a')

    def test_the_folder_is_in_a_submodule_that_is_not_checked_out(self):
        self.marketplace({'name': 'a', 'source': './plugins/a/plugin'})
        self.write(self.root, '.gitmodules', '')
        self.assertProblem('has to check out submodules')
        (self.root / 'plugins/a/plugin').mkdir(parents=True)
        self.assertProblem('has to check out submodules')

    def test_the_folder_holds_no_plugin(self):
        self.write(self.root, 'plugins/a/README.md', '')
        self.marketplace({'name': 'a', 'source': './plugins/a'})
        self.assertProblem('holds no plugin')
        self.marketplace({'name': 'a', 'source': './plugins/a', 'mcpServers': {'a': {'command': 'a'}}})
        self.assertEqual(self.run_check(), ([], []))

    def test_the_folder_is_outside_the_repository(self):
        self.plugin('a', 'a', root=self.top)
        for source in ('./../a', './link'):
            self.marketplace({'name': 'a', 'source': source})
            if source == './link':
                (self.root / 'link').symlink_to(self.top / 'a')
            with self.subTest(source):
                self.assertProblem('outside this repository')

    def test_the_versions_differ(self):
        self.plugin('plugins/a', 'a', version='1.0.1')
        self.marketplace({'name': 'a', 'source': './plugins/a', 'version': '1.0.0'})
        self.assertProblem('the entry has version 1.0.0, its plugin.json 1.0.1')

    def test_only_one_of_them_has_a_version(self):
        self.plugin('plugins/a', 'a', version='1.0.1')
        self.plugin('plugins/b', 'b')
        self.marketplace({'name': 'a', 'source': './plugins/a'}, {'name': 'b', 'source': './plugins/b', 'version': '1.0.0'})
        self.assertEqual(self.run_check(), ([], []))

    def test_the_names_differ(self):
        self.plugin('plugins/a', 'b')
        self.marketplace({'name': 'a', 'source': './plugins/a'})
        self.assertProblem("has the name 'b'")

    def test_the_plugin_json_is_broken(self):
        self.write(self.root, f'plugins/a/{check.PLUGIN_MANIFEST}', '{')
        self.marketplace({'name': 'a', 'source': './plugins/a'})
        self.assertProblem('not valid JSON')

    def test_the_root_for_plugins(self):
        self.plugin('plugins/a', 'a')
        self.plugin('.', 'top')
        self.marketplace({'name': 'a', 'source': 'a'}, {'name': 'top', 'source': '.'},
                         metadata={'pluginRoot': './plugins'})
        self.assertEqual(self.run_check(), ([], []))

    def test_a_link_and_a_byte_order_mark(self):
        self.write(self.root, f'src/a/{check.PLUGIN_MANIFEST}', '\ufeff{"name": "a"}')
        (self.root / 'plugins').mkdir()
        (self.root / 'plugins/a').symlink_to('../src/a')
        self.marketplace({'name': 'a', 'source': './plugins/a'})
        self.assertEqual(self.run_check(), ([], []))

    def test_a_plugin_that_no_entry_names(self):
        self.plugin('plugins/a', 'a')
        self.marketplace()
        self.assertEqual(self.run_check(), ([], ['plugins/a is a plugin that no entry names']))


class OtherRepositories(Case):
    def setUp(self):
        super().setUp()
        self.other = self.top / 'other'
        self.plugin('.', 'a', root=self.other, version='1.0.0')
        self.plugin('sub/b', 'b', root=self.other)
        self.sha = self.commit(self.other)
        protocols = mock.patch.object(check, 'PROTOCOLS', 'file')
        protocols.start()
        self.addCleanup(protocols.stop)

    def source(self, **fields):
        return {'source': 'url', 'url': self.other.as_uri(), **fields}

    def test_the_whole_repository_and_a_folder_of_it(self):
        self.marketplace({'name': 'a', 'source': self.source()}, {'name': 'a', 'source': self.source(ref='main')},
                         {'name': 'a', 'source': self.source(sha=self.sha)},
                         {'name': 'b', 'source': self.source(source='git-subdir', path='sub/b')})
        self.assertEqual(self.run_check(), ([], []))

    def test_the_folder_is_missing(self):
        self.marketplace({'name': 'b', 'source': self.source(source='git-subdir', path='sub/c')})
        self.assertProblem('has no folder sub/c')

    def test_the_branch_is_missing(self):
        self.marketplace({'name': 'a', 'source': self.source(ref='gone')})
        self.assertProblem('at gone cannot be read without a login')

    def test_only_a_branch_or_a_tag_is_a_ref(self):
        subprocess.run(['git', 'tag', 'v1'], cwd=self.other, check=True)
        self.marketplace({'name': 'a', 'source': self.source(ref='v1')})
        self.assertEqual(self.run_check(), ([], []))
        for ref in (self.sha, 'refs/heads/main'):
            self.marketplace({'name': 'a', 'source': self.source(ref=ref)})
            with self.subTest(ref):
                self.assertProblem('cannot be read')

    def test_it_holds_no_plugin(self):
        self.marketplace({'name': 'b', 'source': self.source(source='git-subdir', path='sub')})
        self.assertProblem('holds no plugin')

    def test_links_are_followed(self):
        (self.other / '.claude-plugin').rename(self.other / 'manifest')
        (self.other / '.claude-plugin').symlink_to('manifest')
        self.commit(self.other)
        self.marketplace({'name': 'c', 'source': self.source()})
        self.assertProblem("has the name 'a'")

    def test_what_claude_code_finds_in_it(self):
        self.marketplace({'name': 'a', 'source': self.source()}, {'name': 'b', 'source': './b'})
        self.plugin('b', 'b')
        script = '''#!/bin/sh
[ -d "$3/clone" ] && message="in the plugin" || message="in the marketplace"
echo '{"manifest": {"file": "'"$3"'/f", "warnings": [], "errors": [{"path": "x", "message": "both"}]}, "contents":
  [{"file": "'"$3"'/clone/h", "warnings": [], "errors": [{"path": "y", "message": "'"$message"'"}]}]}'
'''
        (self.top / 'bin/claude').write_text(script)
        self.assertEqual(self.run_check()[0],
                         ['f: x: both', 'clone/h: y: in the marketplace', 'a: clone/h: y: in the plugin'])

    def test_the_repository_is_missing(self):
        self.marketplace({'name': 'a', 'source': {'source': 'url', 'url': (self.top / 'gone').as_uri()}})
        self.assertProblem('cannot be read without a login')

    def test_the_versions_differ(self):
        self.marketplace({'name': 'a', 'source': self.source(), 'version': '0.9.0'})
        self.assertProblem('the entry has version 0.9.0, its plugin.json 1.0.0')

    def test_an_address_cannot_run_a_command(self):
        for url in (f'ext::touch {self.top}/ran', f'--upload-pack=touch {self.top}/ran'):
            self.marketplace({'name': 'a', 'source': self.source(url=url)})
            with self.subTest(url):
                self.assertProblem('cannot be read')
                self.assertFalse((self.top / 'ran').exists())

    def test_the_addresses_of_github(self):
        for source in ({'source': 'url', 'url': 'o/r'}, {'source': 'github', 'repo': 'https://github.com/o/r'}):
            with self.assertRaises(LookupError):
                check.address(source)
        for source in ({'source': 'github', 'repo': 'o/r'}, {'source': 'git-subdir', 'url': 'o/r'},
                       {'source': 'url', 'url': 'git@github.com:o/r.git'},
                       {'source': 'url', 'url': 'ssh://git@github.com/o/r.git'}):
            self.assertEqual(check.address(source), 'https://github.com/o/r.git')

    def test_other_kinds_of_source(self):
        self.marketplace({'name': 'a', 'source': {'source': 'npm', 'package': 'a'}})
        self.assertEqual(self.run_check(), ([], ["a: a source of the kind 'npm' is not checked"]))


class Removed(Case):
    def setUp(self):
        super().setUp()
        for name in ('a', 'b'):
            self.plugin(f'plugins/{name}', name)
        self.a, self.b = ({'name': name, 'source': f'./plugins/{name}'} for name in ('a', 'b'))
        self.marketplace(self.a, renames={'old': 'a'})
        self.base = self.commit(self.root)

    def test_nothing_was_removed(self):
        self.marketplace(self.a, self.b, renames={'old': 'a'})
        self.assertEqual(self.run_check(base=self.base), ([], []))

    def test_removed_without_a_word(self):
        self.marketplace(self.b, renames={'old': 'b'})
        self.assertProblem('a: it is no longer listed', base=self.base)

    def test_renamed_or_removed_in_renames(self):
        for target in ('b', None):
            self.marketplace(self.b, renames={'old': 'a', 'a': target})
            self.assertEqual(self.run_check(base=self.base)[0], [])

    def test_a_line_of_renames_was_removed(self):
        self.marketplace(self.a, self.b)
        self.assertProblem('old: it is no longer listed', base=self.base)

    def test_a_new_marketplace(self):
        self.commit(self.top / 'marketplace')
        (self.root / check.MANIFEST).unlink()
        base = self.commit(self.root)
        self.marketplace(self.a, self.b)
        self.assertEqual(self.run_check(base=base), ([], []))

    def test_a_marketplace_in_a_subfolder(self):
        top, self.root = self.root, self.root / 'sub'
        self.marketplace({'name': 'c', 'source': './c'})
        base = self.commit(top)
        self.marketplace()
        self.assertProblem('c: it is no longer listed', base=base)

    def test_the_base_commit_is_missing(self):
        with self.assertRaisesRegex(check.CannotCheck, 'not in this clone'):
            self.run_check(base='1' * 40)


class Report(Case):
    def setUp(self):
        super().setUp()
        self.marketplace()
        self.report['manifest']['errors'] = [{'path': 'plugins[0].name', 'message': 'Plugin name "x" is reserved'}]
        self.report['manifest']['warnings'] = [{'path': 'homepage', 'message': 'Unknown field'},
                                               {'path': 'plugins[0].version', 'message': 'reported by this script'}]

    def main(self, *arguments):
        (self.top / 'report.json').write_text(json.dumps(self.report))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = check.main([str(self.root), *arguments])
        return code, output.getvalue()

    def test_what_claude_code_finds(self):
        code, output = self.main()
        self.assertEqual(code, 1)
        self.assertIn('error: .claude-plugin/marketplace.json: plugins[0].name: Plugin name "x" is reserved', output)
        self.assertIn('1 problems, 1 warnings', output)

    def test_a_known_problem(self):
        code, output = self.main('--known', '\n  "x" is reserved\n')
        self.assertEqual(code, 0)
        self.assertIn('warning: known: ', output)

    def test_a_known_problem_that_is_solved(self):
        self.report['manifest']['errors'] = []
        code, output = self.main('--known', '"x" is reserved')
        self.assertEqual(code, 1)
        self.assertIn('take it off the list', output)

    def test_the_text_of_an_annotation(self):
        self.report['manifest']['errors'][0]['message'] = '100%\n::error::made up'
        with mock.patch.dict(os.environ, {'GITHUB_ACTIONS': 'true'}):
            _, output = self.main()
        self.assertIn('100%25%0A::error::made up', output)

    def test_values_of_the_wrong_type(self):
        for plugins in (['x'], 'x', None, [{'name': 'a', 'source': {'source': 'url', 'url': 5}}],
                        [{'name': 'a', 'source': {'source': 'git-subdir', 'url': 'o/r', 'path': 7}}]):
            self.write(self.root, check.MANIFEST, {'name': 'm', 'plugins': plugins})
            with self.subTest(plugins):
                code, output = self.main()
                self.assertEqual(code, 1)
                self.assertIn('"x" is reserved', output)

    def test_no_text_of_the_marketplace_without_escaping(self):
        self.marketplace({'name': 'a', 'source': './' + 'x' * 300 + '##[error]made up'})
        for fault in (None, ValueError('##[error]made up')):
            with mock.patch.dict(os.environ, {'GITHUB_ACTIONS': 'true'}), \
                    mock.patch.object(check, 'leftovers', side_effect=fault, return_value=[]), self.subTest(fault):
                code, output = self.main()
                self.assertEqual(code, 2 if fault else 1)
                for line in output.splitlines()[:-1]:
                    self.assertRegex(line, '^::(error|warning)::')

    def test_the_check_itself_fails(self):
        for report in ('', 'null', '{}'):
            (self.top / 'report.json').write_text(report)
            with self.subTest(report), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(check.main([str(self.root)]), 2)
        with mock.patch.dict(os.environ, {'PATH': ''}), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.main([str(self.root)]), 2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.main([str(self.top)]), 2)


if __name__ == '__main__':
    unittest.main()
