#!/usr/bin/env python3
"""Check that the plugins of a Claude Code marketplace can be installed.

`claude plugin validate` checks the format. This script runs it and adds what it leaves out:

- the version of an entry is the version of its plugin.json (`validate` only warns);
- the folder or repository that an entry names exists, can be read without a login, and holds that plugin;
- `validate` also runs on the plugins in other repositories, which it leaves out by itself;
- an entry that was removed or renamed since the base commit is in `renames`, so that installed copies follow;
- a problem that is already known does not fail the check, but it has to leave the list once it is solved.

Usage: check_marketplace.py [FOLDER] [--base COMMIT] [--known TEXT]
Exit codes: 0 no problem, 1 problems, 2 the check itself could not run.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

MANIFEST = '.claude-plugin/marketplace.json'
PLUGIN_MANIFEST = '.claude-plugin/plugin.json'
# The addresses come from a file that a pull request can change. Git also knows transports that run a command.
PROTOCOLS = 'https:http'
# A folder without a plugin.json is a plugin when it holds one of these, or when its entry has one of these fields.
CONTENTS = ('skills', 'commands', 'agents', 'hooks', 'output-styles', 'themes', 'monitors', 'SKILL.md', '.mcp.json',
            '.lsp.json')
FIELDS = ('skills', 'commands', 'agents', 'hooks', 'outputStyles', 'themes', 'monitors', 'mcpServers', 'lspServers')


class CannotCheck(Exception):
    """The check could not run, which says nothing about the marketplace."""


def git(*args, cwd=None):
    # Without the logins of this computer, because other people do not have them.
    env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0', 'GIT_ASKPASS': 'true', 'GIT_ALLOW_PROTOCOL': PROTOCOLS,
           'GIT_LFS_SKIP_SMUDGE': '1'}
    return subprocess.run(['git', '-c', 'credential.helper=', *args], cwd=cwd, env=env, capture_output=True, text=True,
                          timeout=120)


def last_line(text):
    lines = [line for line in text.strip().splitlines() if line.strip()]
    return lines[-1].strip() if lines else 'no message'


def validate(root):
    """What `claude plugin validate` finds, as (problems, warnings) that are each (where, message)."""
    try:
        result = subprocess.run(['claude', 'plugin', 'validate', str(root), '--json'], capture_output=True, text=True,
                                timeout=300)
        report = json.loads(result.stdout)
        parts = [report['manifest'], *report['contents']]
    except FileNotFoundError:
        raise CannotCheck('the program `claude` is not installed') from None
    except (ValueError, KeyError, TypeError):
        raise CannotCheck(f'`claude plugin validate --json` gave no report: {last_line(result.stderr)}') from None
    problems, warnings = [], []
    for part in parts:
        file = os.path.relpath(part['file'], Path(root).resolve())
        problems += [(f'{file}: {found["path"]}', found['message']) for found in part['errors']]
        # compared below, with an error of its own
        warnings += [(f'{file}: {found["path"]}', found['message']) for found in part['warnings']
                     if not re.fullmatch(r'plugins\[\d+\]\.version', found['path'] or '')]
    return problems, warnings


def address(source):
    """The address of the repository of a source, in the forms that Claude Code takes for that kind."""
    kind = source['source']
    url = source.get('repo' if kind == 'github' else 'url') or ''
    short = re.fullmatch(r'[\w.-]+/[\w.-]+', url)
    if kind == 'github' and not short:
        raise LookupError(f'the "repo" of a source of the kind "github" is owner/repository, not {url!r}')
    if kind == 'url' and short:
        raise LookupError(f'the "url" of a source of the kind "url" is a full address, not {url!r}')
    if short:
        return f'https://github.com/{url}.git'
    return re.sub(r'^(?:ssh://)?git@github\.com[:/]', 'https://github.com/', url)


def fetch(source, clone):
    """Check out a source in another repository, and return the folder of its plugin."""
    ref, sha, url = source.get('ref'), source.get('sha'), address(source)
    path = '' if source['source'] != 'git-subdir' else source.get('path', '').strip('/').removeprefix('./')
    git('init', '-q', clone)
    # A partial clone gets the files later, from a remote with a name.
    git('config', 'remote.origin.url', url, cwd=clone)
    git('config', 'remote.origin.promisor', 'true', cwd=clone)
    # Claude Code takes a ref as the name of a branch or a tag, and of nothing else.
    for what in [sha] if sha else [f'refs/heads/{ref}', f'refs/tags/{ref}'] if ref else ['HEAD']:
        fetched = git('fetch', '-q', '--depth=1', '--filter=blob:none', '--', url, what, cwd=clone)
        if fetched.returncode == 0:
            break
    else:
        at = f' at {sha or ref}' if sha or ref else ''
        raise LookupError(f'{url}{at} cannot be read without a login: {last_line(fetched.stderr)}')
    if path:
        if git('cat-file', '-t', f'FETCH_HEAD:{path}', cwd=clone).stdout.strip() != 'tree':
            raise LookupError(f'{url} has no folder {path}')
        git('sparse-checkout', 'set', '--cone', '--', path, cwd=clone)
    checkout = git('checkout', '-q', 'FETCH_HEAD', cwd=clone)
    if checkout.returncode:
        raise LookupError(f'{url} cannot be checked out: {last_line(checkout.stderr)}')
    return Path(clone, path)


def validate_fetched(root, entry, folder, seen):
    """What `claude plugin validate` finds in a plugin below `root`, without the messages in `seen`."""
    entry = {**entry, 'source': f'./{folder.relative_to(root).as_posix()}'}
    Path(root, MANIFEST).parent.mkdir()
    Path(root, MANIFEST).write_text(
        json.dumps({'name': 'one-entry', 'owner': {'name': 'x'}, 'plugins': [entry]}), encoding='utf-8')
    return [f'{where}: {message}' for where, message in validate(root)[0] if message not in seen]


def local_folder(marketplace, source):
    """The folder of a source that is a path, from the top of the marketplace."""
    root = (marketplace.get('metadata') or {}).get('pluginRoot', '')
    return source if source == '.' or source.startswith('./') else os.path.join(root, source)


def find_local(root, source):
    """The folder of a source in this repository."""
    root = Path(root).resolve()
    folder = (root / source).resolve()
    if folder != root and root not in folder.parents:
        raise LookupError(f'{source} is outside this repository')
    if not folder.is_dir() or not any(folder.iterdir()):
        # A submodule that was not checked out is an empty folder.
        hint = '' if not (root / '.gitmodules').is_file() else \
            '. If it is in a submodule, the workflow has to check out submodules'
        raise LookupError(f'{"the folder is empty:" if folder.is_dir() else "there is no folder"} {source}{hint}')
    return folder


def compare(entry, folder):
    """The problems of an entry with the plugin in a folder."""
    file = folder / PLUGIN_MANIFEST
    if not file.is_file():
        holds = any(os.path.lexists(folder / name) for name in CONTENTS) or any(entry.get(field) for field in FIELDS)
        return [] if holds else ['its source holds no plugin: no plugin.json, skills, hooks or other parts']
    try:
        manifest = json.loads(file.read_text(encoding='utf-8-sig'))
    except ValueError as error:
        return [f'its plugin.json is not valid JSON: {error}']
    if not isinstance(manifest, dict):
        return ['its plugin.json does not hold an object']
    problems = []
    if manifest.get('name') != entry.get('name'):
        problems.append(f'its plugin.json has the name {manifest.get("name")!r}')
    if entry.get('version') and manifest.get('version') and entry['version'] != manifest['version']:
        problems.append(f'the entry has version {entry["version"]}, its plugin.json {manifest["version"]}')
    return problems


def check_entry(root, marketplace, entry, seen=()):
    """The problems of one entry, and a note when it is not checked. `seen` has what `validate` said about the whole."""
    source = entry.get('source')
    kind = source.get('source') if isinstance(source, dict) else None
    try:
        if isinstance(source, str):
            return compare(entry, find_local(root, local_folder(marketplace, source))), None
        if kind in ('github', 'url', 'git-subdir'):
            with tempfile.TemporaryDirectory() as root:
                folder = fetch(source, Path(root, 'clone'))
                return compare(entry, folder) or validate_fetched(root, entry, folder, seen), None
        return [], f'a source of the kind {kind!r} is not checked'
    except LookupError as error:
        return [str(error)], None
    except subprocess.TimeoutExpired:
        return ['its repository did not answer within two minutes'], None
    except OSError as error:
        return [f'its source cannot be read: {error.strerror}'], None
    except (AttributeError, TypeError):
        return [], 'not checked further, because a value in its entry has the wrong type'


def names(marketplace):
    return {entry.get('name') for entry in marketplace.get('plugins', [])}


def check_removed(root, marketplace, base):
    """Entries, and lines of `renames`, that the base commit has and this version has lost."""
    shown = git('show', f'{base}:./{MANIFEST}', cwd=root)     # ./ is the folder, not the top of the repository
    if shown.returncode:
        if git('cat-file', '-e', f'{base}^{{commit}}', cwd=root).returncode:
            raise CannotCheck(f'the base commit {base} is not in this clone')
        return []       # the marketplace is new
    try:
        before = json.loads(shown.stdout)
    except ValueError:
        return []
    kept = names(marketplace) | set(marketplace.get('renames') or {})
    gone = (names(before) | set(before.get('renames') or {})) - kept
    return [f'{name}: it is no longer listed, and "renames" does not say where it went. Add "{name}": "<new name>", or '
            f'"{name}": null when it has left this marketplace' for name in sorted(gone, key=str)]


def leftovers(root, marketplace):
    """Folders below plugins/ that no entry names."""
    root = Path(root).resolve()
    used = {(root / local_folder(marketplace, entry['source'])).resolve()
            for entry in marketplace['plugins'] if isinstance(entry.get('source'), str)}
    return [f'{file.parent.parent.relative_to(root)} is a plugin that no entry names'
            for file in sorted(root.glob(f'plugins/*/{PLUGIN_MANIFEST}')) if file.parent.parent.resolve() not in used]


def check(root, base=None, known=()):
    """Everything, as (problems, warnings)."""
    try:
        marketplace = json.loads((Path(root) / MANIFEST).read_text(encoding='utf-8-sig'))
    except FileNotFoundError:
        raise CannotCheck(f'there is no {MANIFEST} in {root}') from None
    except ValueError as error:
        return [f'{MANIFEST} is not valid JSON: {error}'], []
    errors, hints = validate(root)
    problems, warnings = [[f'{where}: {message}' for where, message in found] for found in (errors, hints)]
    plugins = marketplace.get('plugins') if isinstance(marketplace, dict) else None
    if not isinstance(plugins, list) or not all(isinstance(entry, dict) for entry in plugins):
        return problems or [f'{MANIFEST} has no list of plugins'], warnings
    seen = {message for _, message in errors}
    for entry in plugins:
        found, note = check_entry(root, marketplace, entry, seen)
        problems += [f'{entry.get("name")}: {problem}' for problem in found]
        warnings += [f'{entry.get("name")}: {note}'] if note else []
    if base:
        problems += check_removed(root, marketplace, base)
    warnings += leftovers(root, marketplace)

    left = []
    unused = set(known)
    for problem in problems:
        matches = {text for text in known if text in problem}
        unused -= matches
        (warnings.append(f'known: {problem}') if matches else left.append(problem))
    left += [f'the known problem {text!r} did not occur: take it off the list' for text in sorted(unused)]
    return left, warnings


def report(kind, message):
    if os.environ.get('GITHUB_ACTIONS') == 'true':
        message = message.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
        print(f'::{kind}::{message}')
    else:
        print(f'{kind}: {message}')


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('folder', nargs='?', default='.')
    parser.add_argument('--base', help='the commit to compare with, to find plugins that were removed or renamed')
    parser.add_argument('--known', default='', help='known problems, one per line, each a part of the message')
    options = parser.parse_args(arguments)
    try:
        problems, warnings = check(options.folder, options.base or None,
                                   [line.strip() for line in options.known.splitlines() if line.strip()])
    except CannotCheck as error:
        report('error', f'The check could not run: {error}')
        return 2
    except Exception as error:      # a traceback could show text that the runner takes for a command
        report('error', f'The check stopped with a fault of its own: {error!r}')
        return 2
    for warning in warnings:
        report('warning', warning)
    for problem in problems:
        report('error', problem)
    print(f'{len(problems)} problems, {len(warnings)} warnings')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
