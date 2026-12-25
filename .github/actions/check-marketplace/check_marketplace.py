#!/usr/bin/env python3
"""Check that the plugins of a Claude Code marketplace can be installed.

`claude plugin validate` checks the format. This script runs it and adds what it leaves out:

- the version of an entry is the version of its plugin.json (`validate` only warns);
- the folder or repository that an entry names exists, can be read without a login, and holds that plugin;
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
PROTOCOLS = 'https'


class CannotCheck(Exception):
    """The check could not run, which says nothing about the marketplace."""


def git(*args, cwd=None):
    env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0', 'GIT_ALLOW_PROTOCOL': PROTOCOLS, 'GIT_LFS_SKIP_SMUDGE': '1'}
    return subprocess.run(['git', *args], cwd=cwd, env=env, capture_output=True, text=True, timeout=120)


def last_line(text):
    lines = [line for line in text.strip().splitlines() if line.strip()]
    return lines[-1].strip() if lines else 'no message'


def validate(root):
    """What `claude plugin validate` finds, as (problems, warnings)."""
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
        problems += [f'{file}: {found["path"]}: {found["message"]}' for found in part['errors']]
        # compared below, with an error of its own
        warnings += [f'{file}: {found["path"]}: {found["message"]}' for found in part['warnings']
                     if not re.fullmatch(r'plugins\[\d+\]\.version', found['path'] or '')]
    return problems, warnings


def address(source):
    """The https address of the repository of a source."""
    url = source.get('url') or source.get('repo') or ''
    if re.fullmatch(r'[\w.-]+/[\w.-]+', url):
        return f'https://github.com/{url}.git'
    return re.sub(r'^(?:ssh://)?git@github\.com[:/]', 'https://github.com/', url)


def read_remote(source, folder):
    """The plugin.json of a source in another repository: its text, or None when the plugin has none."""
    ref, sha, url = source.get('ref'), source.get('sha'), address(source)
    path = '' if source['source'] != 'git-subdir' else source.get('path', '').strip('/').removeprefix('./')
    git('init', '-q', folder)
    fetched = git('fetch', '-q', '--depth=1', '--filter=blob:none', '--', url, sha or ref or 'HEAD', cwd=folder)
    if fetched.returncode:
        at = f' at {sha or ref}' if sha or ref else ''
        raise LookupError(f'{url}{at} cannot be read without a login: {last_line(fetched.stderr)}')
    git('remote', 'add', 'origin', url, cwd=folder)
    git('config', 'remote.origin.promisor', 'true', cwd=folder)
    if path and git('cat-file', '-t', f'FETCH_HEAD:{path}', cwd=folder).stdout.strip() != 'tree':
        raise LookupError(f'{url} has no folder {path}')
    shown = git('show', f'FETCH_HEAD:{path + "/" if path else ""}{PLUGIN_MANIFEST}', cwd=folder)
    return shown.stdout if shown.returncode == 0 else None


def read_local(root, source):
    """The plugin.json of a source in this repository, in the same form."""
    root = Path(root).resolve()
    folder = (root / source).resolve()
    if folder != root and root not in folder.parents:
        raise LookupError(f'{source} is outside this repository')
    if not folder.is_dir():
        # A submodule that was not checked out is an empty folder.
        hint = '' if not (root / '.gitmodules').is_file() else \
            '. If it is in a submodule, the workflow has to check out submodules'
        raise LookupError(f'there is no folder {source}{hint}')
    file = folder / PLUGIN_MANIFEST
    return file.read_text(encoding='utf-8') if file.is_file() else None


def local_folder(marketplace, source):
    """The folder of a source that is a path, from the top of the repository."""
    root = (marketplace.get('metadata') or {}).get('pluginRoot', '')
    return source if source.startswith('./') else os.path.join(root, source)


def check_entry(root, marketplace, entry):
    """The problems of one entry, and a note when its kind of source is not checked."""
    source = entry.get('source')
    try:
        if isinstance(source, str):
            text = read_local(root, local_folder(marketplace, source))
        elif isinstance(source, dict) and source.get('source') in ('github', 'git', 'url', 'git-subdir'):
            with tempfile.TemporaryDirectory() as folder:
                text = read_remote(source, folder)
        else:
            kind = source.get('source') if isinstance(source, dict) else source
            return [], f'a source of the kind {kind!r} is not checked'
        if text is None:
            return [], None
        manifest = json.loads(text)
    except LookupError as error:
        return [str(error)], None
    except ValueError as error:
        return [f'its plugin.json is not valid JSON: {error}'], None
    except subprocess.TimeoutExpired:
        return ['its repository did not answer within two minutes'], None
    except OSError as error:
        return [f'its source cannot be read: {error.strerror}'], None
    except (AttributeError, TypeError):
        return [], 'not checked further, because a value in its entry has the wrong type'
    if not isinstance(manifest, dict):
        return ['its plugin.json does not hold an object'], None
    problems = []
    if manifest.get('name') != entry.get('name'):
        problems.append(f'its plugin.json has the name {manifest.get("name")!r}')
    if entry.get('version') and manifest.get('version') and entry['version'] != manifest['version']:
        problems.append(f'the entry has version {entry["version"]}, its plugin.json {manifest["version"]}')
    return problems, None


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
            for file in sorted(root.glob(f'plugins/*/{PLUGIN_MANIFEST}')) if file.parent.parent not in used]


def check(root, base=None, known=()):
    """Everything, as (problems, warnings)."""
    try:
        marketplace = json.loads((Path(root) / MANIFEST).read_text(encoding='utf-8'))
    except FileNotFoundError:
        raise CannotCheck(f'there is no {MANIFEST} in {root}') from None
    except ValueError as error:
        return [f'{MANIFEST} is not valid JSON: {error}'], []
    problems, warnings = validate(root)
    plugins = marketplace.get('plugins') if isinstance(marketplace, dict) else None
    if not isinstance(plugins, list) or not all(isinstance(entry, dict) for entry in plugins):
        return problems or [f'{MANIFEST} has no list of plugins'], warnings
    for entry in plugins:
        found, note = check_entry(root, marketplace, entry)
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
    except Exception as error:      # a traceback could carry text of the marketplace that the runner takes for a command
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
