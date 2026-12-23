## 1. Tests first

- [x] 1.1 `tests/binary-install/test_wrappers.py` runs its tests for all ten wrappers, and has the three Examples of the wrapper of agent-cacher that installs two programs; verification: they fail on the commit before the wrappers change.
- [x] 1.2 The download is checked before it replaces the installed binary, and a failed download keeps the installed version and shows the reason: the stand-in for `curl` reports status 200 before a transfer stops, and the tests have a stopped transfer without a checksum and a text with `#!` after its first character; verification: a hook or a wrapper that ignores the exit status of `curl`, or does not look at the first character, makes a test fail.

## 2. Wrappers

- [x] 2.1 [after: 1.1] The wrapper of agent-cacher installs two programs, each with the shared functions; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.2 [after: 1.1] The wrappers download a release without the GitHub API and carry the same install functions: the wrapper of `che-biblatex-mcp` uses them and names the release of its binary, and `.claude/rules/plugin-versioning.md` says so for both plugins; verification: `python3 tests/binary-install/test_wrappers.py`.
