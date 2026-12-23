## 1. Tests first

- [x] 1.1 `tests/binary-install/test_update_commands.py` runs the five hooks in a temporary home directory with a fake `curl` and executes the commands they print; every Example of the spec has a test with its `spectra-scenario` marker; verification: the new tests fail on the commit before the hooks change.

## 2. Hooks

- [x] 2.1 [after: 1.1] Install and update commands replace the binary by rename, the download is checked before it replaces the installed binary, and a failed download keeps the installed version and shows the reason: the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-things-mcp`, `che-zotero-mcp` and `gifthub` print the command built by one function; the hooks carry the same command builder; verification: `python3 tests/binary-install/test_update_commands.py`.
- [x] 2.2 [after: 2.1] The version lookup follows a transferred repository: `che-things-mcp` and `che-apple-notes-mcp` report the tag of the final redirect; verification: the test of the Example "transferred repository".
- [x] 2.3 [after: 2.1] Installs that run without the user follow the same steps: the automatic install of `che-things-mcp` runs the printed command and shows a failure, and `plugins/gifthub/hooks/auto-install.sh` renames a finished copy; verification: the tests of the two Examples of that requirement.

## 3. Documentation

- [x] 3.1 [after: 2.1] The manual install steps in the READMEs of `che-things-mcp` and `che-duckdb-mcp` download or copy to a new file and rename it, and state how to compare the SHA-256; verification: content review of both sections.
