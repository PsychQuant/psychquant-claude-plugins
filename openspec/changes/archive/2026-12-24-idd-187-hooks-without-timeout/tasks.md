## 1. Tests first

- [x] 1.1 `tests/binary-install/test_update_commands.py` covers the Examples about a system without `timeout`, a program that does not end, and a registration that succeeds or fails; verification: the first and the last fail on the commit before the hooks change.

## 2. Hooks

- [x] 2.1 [after: 1.1] A hook offers only a newer version: three hooks ask for the version with a function that works without `timeout`, and the hooks carry the same command builder and the same copy of that function; verification: `python3 tests/binary-install/test_update_commands.py`.
- [x] 2.2 [after: 1.1] Installs that run without the user follow the same steps: the hook of `che-things-mcp` reports a registration only when it succeeded; verification: `python3 tests/binary-install/test_update_commands.py`.
