## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` covers each Example with a fake `launchctl` and a home directory of its own; verification: they fail with the script before this change.

## 2. Script

- [x] 2.1 [after: 1.1] The task is installed for any path, and The state names an old script: `inbox-install.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
