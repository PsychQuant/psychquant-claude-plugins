## 1. Hook

- [x] 1.1 The hook asks for a call with one of the three flags and says nothing for others (requirement: The person is asked before Safari comes to the front); verification: `python3 tests/safari-browser/test_ask_before_front.py`.
- [x] 1.2 [after: 1.1] In Claude Code itself the hook stops a Bash command with a flag, by name and by path, and an MCP call; verification: runs with `-p` and `--plugin-dir`, with commands that only print their help.

## 2. Texts

- [x] 2.1 The skills say to look for a way without the flag first (requirement: The skills prefer a way that stays behind the person); verification: `python3 tests/safari-browser/test_guidance.py`.
