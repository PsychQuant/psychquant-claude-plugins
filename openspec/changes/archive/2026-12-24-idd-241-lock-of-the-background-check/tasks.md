## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` with checks at the same time and one that is killed; verification: with the script before this change, a copy that has its `/tmp` replaced shows each of the three problems.

## 2. Script

- [x] 2.1 [after: 1.1] One check of a project at a time: `inbox-daemon.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
