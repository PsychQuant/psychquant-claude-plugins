## 1. Removal

- [x] 1.1 The plugin `che-latex-mcp` and its entry in the marketplace are gone, and `README.md` says where it is now; verification: `marketplace.json` parses, and `git grep che-latex-mcp` finds only the note in `README.md` and earlier changes.

## 2. Tests

- [x] 2.1 [after: 1.1] The wrappers download a release without the GitHub API, a wrapper checks its download and replaces the binary by rename, a wrapper whose download fails keeps the installed binary and names the reason, the wrappers carry the same install functions, and a wrapper of a replaced plugin version leaves the installed binary as it is: the tests run the nine wrappers; verification: `python3 tests/binary-install/test_wrappers.py`.
