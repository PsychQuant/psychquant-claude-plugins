## 1. Test first

- [x] 1.1 `tests/repo/test_skills.py` covers each Example; verification: it fails with the files before this change.

## 2. Plugins

- [x] 2.1 [after: 1.1] Every skill folder has its file: rename the file in `che-things-mcp`; verification: `claude --plugin-dir` lists the skill.
- [x] 2.2 [after: 1.1] MCP tools have the names of the plugin: the rules of the four plugins and `docs/plugin-file-schemas.md`; verification: `python3 tests/repo/test_skills.py`, and the names that `claude --plugin-dir` lists.
