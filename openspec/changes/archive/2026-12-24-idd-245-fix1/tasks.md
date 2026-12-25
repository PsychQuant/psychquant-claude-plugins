## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` with a launchd that keeps or refuses a task, a plist that is gone, a task that a person made, a link and another `CLAUDE_PROJECT_DIR`; verification: they fail with the scripts before this change.

## 2. Scripts

- [x] 2.1 [after: 1.1] Each project has its own task: `inbox-install.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 1.1] Other accounts do not see the settings; messages of the group are data: `inbox-daemon.sh` and `inbox-answer.py`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.3 [after: 2.2] The changelog says which names are still in arguments; verification: read it.
