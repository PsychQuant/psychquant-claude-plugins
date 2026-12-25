## 1. Tests first

- [x] 1.1 `tests/binary-install/test_wrappers.py` runs the eight wrappers in a temporary home directory with a fake `curl`, and `tests/binary-install/test_update_commands.py` runs the version lookup of all five hooks; every Example of the spec has a test with its `spectra-scenario` marker; verification: the new tests fail on the commit before the scripts change.

## 2. Scripts

- [x] 2.1 [after: 1.1] The wrappers download a release without the GitHub API, a wrapper checks its download and replaces the binary by rename, and a wrapper whose download fails keeps the installed binary and names the reason: `bin/che-apple-notes-mcp-wrapper.sh`, `bin/che-duckdb-mcp-wrapper.sh`, `bin/che-latex-mcp-wrapper.sh`, `bin/che-pixel-mcp-wrapper.sh`, `bin/che-svg-mcp-wrapper.sh`, `bin/che-things-mcp-wrapper.sh`, `bin/che-xcode-mcp-wrapper.sh` and `bin/che-zotero-mcp-wrapper.sh`; the wrappers carry the same install functions; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.2 [after: 1.1] The version lookup follows a transferred repository, and the download is checked before it replaces the installed binary: the five SessionStart hooks read the version from the redirect of `releases/latest` with one function; verification: `python3 tests/binary-install/test_update_commands.py`.
