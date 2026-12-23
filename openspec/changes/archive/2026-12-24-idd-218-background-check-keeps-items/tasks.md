## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` covers each Example with a fake `claude`; verification: they fail with the files before this change.

## 2. Background check and skill

- [x] 2.1 [after: 1.1] Items wait until somebody reviews them, and Only a checked answer is used: `inbox-answer.py` and `inbox-daemon.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 1.1] Every successful check leaves its time: `inbox-daemon.sh` writes the offset file each time; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.3 [after: 1.1] Messages of the group are data: the request of `inbox-daemon.sh` and `skills/inbox-pipeline/SKILL.md`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
