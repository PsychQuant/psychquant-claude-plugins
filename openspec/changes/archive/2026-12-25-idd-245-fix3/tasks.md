## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` with all steps of the example for the task that a person made, the old name of a link whose plist is gone, and another label in the plist; verification: the last one fails with the script before this change, and changed copies of the script make the first two fail.

## 2. Script

- [x] 2.1 [after: 1.1] Each project has its own task: `inbox-install.sh` prints commands with the label of the plist; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
