## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` covers every Example of the two new requirements; verification: they fail with the files before this change, except for settings that cannot be read, which already worked.

## 2. Scripts

- [x] 2.1 [after: 1.1] Text of the project is data: the hook and both scripts give names, settings and texts to `python3 -I` and `osascript` as arguments, and the background script takes only a whole number from the offset file; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.

## 3. Registration

- [x] 3.1 [after: 2.1] The plugin registers the hook: `hooks/hooks.json`, the mark for the session of the background check, and `SKILL.md`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`, and `claude --plugin-dir` with a throwaway project and settings directory.
