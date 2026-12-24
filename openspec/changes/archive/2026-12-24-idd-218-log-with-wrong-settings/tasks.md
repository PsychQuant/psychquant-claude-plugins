## 1. Test first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py`: the long log with settings that name no group; verification: it fails before this change.

## 2. Script

- [x] 2.1 [after: 1.1] The log stays short: `inbox-daemon.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
