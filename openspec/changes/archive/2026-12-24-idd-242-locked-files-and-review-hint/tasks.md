## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` with long names, locked files, the settings of the session and the reminder; verification: they fail before this change.

## 2. Scripts

- [x] 2.1 [after: 1.1] Items wait until somebody reviews them: `inbox-answer.py`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 1.1] Messages of the group are data: `inbox-daemon.sh`; verification: the same test.
- [x] 2.3 [after: 1.1] The plugin registers the hook, and Items that wait for a review are data: `inbox-check.sh`; verification: the same test.
