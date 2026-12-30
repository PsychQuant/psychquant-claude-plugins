## 1. Removal

- [x] 1.1 The plugin `che-biblatex-mcp` is in `archive/`, its entry in the marketplace is gone, and `README.md` says what replaces it; verification: `claude plugin validate .`, and `git grep che-biblatex-mcp` finds only `archive/`, the notes, `renames` and earlier changes.

## 2. Tests

- [x] 2.1 [after: 1.1] The tests of `plugin-binary-install` run the eight wrappers; verification: `python3 tests/binary-install/test_wrappers.py`.
