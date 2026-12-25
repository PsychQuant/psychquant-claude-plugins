## 1. Tests first

- [x] 1.1 `tests/binary-install` covers the Examples about a wrapper without `plugin.json`, a first install by a hook, a child process and an ignored alarm, and the server of `agent-cacher` during the download of `cacher`; verification: the new tests fail on the commit before the plugins change.

## 2. Wrappers and hooks

- [x] 2.1 [after: 1.1] The wrappers download a release without the GitHub API: the wrapper of `che-apple-notes-mcp` names the release of its binary in its own text; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.2 [after: 1.1] A first install by a hook gives the version that the wrapper wants, installs that run without the user follow the same steps, install and update commands replace the binary by rename, the download is checked before it replaces the installed binary, and the hooks carry the same command builder; verification: both files in `tests/binary-install`.
- [x] 2.3 [after: 1.1] A hook offers only a newer version: without `timeout` the limit reaches the child processes and works with an ignored alarm; verification: `python3 tests/binary-install/test_update_commands.py`.
- [x] 2.4 [after: 1.1] The wrapper of agent-cacher installs two programs, `cacher` in the background and one session at a time; verification: `python3 tests/binary-install/test_wrappers.py`.

## 3. Documentation

- [x] 3.1 [after: 2.1, 2.2, 2.3, 2.4] The CHANGELOG of the four plugins, the README of `agent-cacher` and `.claude/rules/plugin-versioning.md` describe the new behaviour; verification: read them.
