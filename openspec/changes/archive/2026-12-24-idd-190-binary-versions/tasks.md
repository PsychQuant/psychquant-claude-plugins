## 1. Tests first

- [x] 1.1 `tests/binary-install/test_wrappers.py` lists the two plugins among those that name their release, and has a record of a version without a release; verification: the tests fail with the wrappers from before.

## 2. Wrappers

- [x] 2.1 [after: 1.1] The wrappers download a release without the GitHub API: the wrappers of `che-duckdb-mcp` and `che-things-mcp` name v2.3.0 and v1.7.1; verification: `python3 tests/binary-install/test_wrappers.py`.

## 3. Rule

- [x] 3.1 `.claude/rules/plugin-versioning.md` lists nine plugins and the two release numbers to leave out; verification: read it beside the wrappers.
