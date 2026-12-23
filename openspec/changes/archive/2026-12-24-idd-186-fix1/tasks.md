## 1. Test first

- [x] 1.1 `tests/binary-install/test_update_commands.py` has a registration that succeeds with a text; verification: the test fails before the hook changes.

## 2. Hook

- [x] 2.1 [after: 1.1] Installs that run without the user follow the same steps: the hook of `che-things-mcp` shows what `claude` said when the registration succeeds; verification: `python3 tests/binary-install/test_update_commands.py`.
