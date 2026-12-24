## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` covers the changed Examples and the long log; verification: the long log and the title fail with the scripts before this change.

## 2. Scripts

- [x] 2.1 [after: 1.1] The log stays short, Only a checked answer is used, Items wait until somebody reviews them, Every successful check leaves its time, and Messages of the group are data: `inbox-daemon.sh` and `inbox-answer.py`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
