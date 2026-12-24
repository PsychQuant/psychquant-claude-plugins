## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` with programs of the same name on PATH, the flags of `claude`, links, a pipe as the log and absolute paths; verification: they fail before this change.

## 2. Scripts and texts

- [x] 2.1 [after: 1.1] The script gets the messages, Messages of the group are data, and The log stays short: `inbox-daemon.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 1.1] Items wait until somebody reviews them: `inbox-answer.py`; verification: the same test.
- [x] 2.3 [after: 1.1] The task is installed for any path, and The state names an old script: `inbox-install.sh`; verification: the same test.
- [x] 2.4 [after: 1.1] The person who reviews asks the questions: the skill; verification: the same test.
