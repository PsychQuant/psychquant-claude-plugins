## 1. Tests first

- [x] 1.1 `tests/binary-install/test_wrappers.py` covers the Examples about an old session, a page in place of the binary, the version of the plugin and the redirects; verification: the first three fail on the commit before the wrappers change, and removing any `-L` of a wrapper or a hook makes a test fail.
- [x] 1.2 The stand-in for `curl` in `tests/binary-install/test_update_commands.py` answers with a redirect without `-L` and records every address, and the tests of both files run copies of the scripts that do not look into `/usr/local/bin`; verification: no test is skipped for a binary in that directory.

## 2. Wrappers

- [x] 2.1 [after: 1.1] A wrapper of a replaced plugin version leaves the installed binary as it is, in all eight wrappers; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.2 [after: 1.1] A wrapper checks its download and replaces the binary by rename: the shared functions refuse a file that does not begin like a program; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.3 [after: 1.1] The wrappers download a release without the GitHub API: the wrappers of `che-pixel-mcp`, `che-svg-mcp`, `che-xcode-mcp` and `che-zotero-mcp` name the release of their binary, and `.claude/rules/plugin-versioning.md` says so; verification: `python3 tests/binary-install/test_wrappers.py`.
