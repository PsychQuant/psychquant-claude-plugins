## 1. Tests first

- [x] 1.1 `tests/binary-install/test_update_commands.py` covers the Examples of the Scenario "The installed program does not end" for all five hooks, with the `timeout` of this system and without one, and five identical copies of the function that asks for the version; verification: the changed tests fail before the hooks change.

## 2. Hooks

- [x] 2.1 [after: 1.1] A hook offers only a newer version: the function takes the whole command and calls `timeout -s KILL 2`; verification: `python3 tests/binary-install/test_update_commands.py Hooks`.
- [x] 2.2 [after: 1.1] The hooks carry the same command builder: the hooks of `che-zotero-mcp` and `gifthub` use the function, with nothing on standard input; verification: `python3 tests/binary-install/test_update_commands.py Hooks`.

## 3. Documents

- [x] 3.1 The wrapper of agent-cacher installs two programs: the delta limits the sentence about the record to an interrupted install, as the code does; verification: `python3 tests/binary-install/test_wrappers.py` passes unchanged.
- [x] 3.2 [after: 2.2] The unreleased part of the five changelogs says what changed; verification: read them.
