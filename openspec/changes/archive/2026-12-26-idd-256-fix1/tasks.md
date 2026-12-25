## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py`: the cases of the first review; verification: they fail with the script of the first round, or with the wrong version that the review named.

## 2. Script

- [x] 2.1 [after: 1.1] Each project has its own task: `plugins/che-bot-toolkit/scripts/inbox-install.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
