## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` with projects of the same name, tasks of older versions and a record of all arguments; verification: they fail with the scripts before this change.

## 2. Scripts

- [x] 2.1 [after: 1.1] Each project has its own task, and the task is installed for any path: `inbox-install.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 1.1] Other accounts do not see the settings; messages of the group are data and text of the project is data: `inbox-daemon.sh` and `inbox-answer.py`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.

## 3. Documents

- [x] 3.1 [after: 2.1] The skill `inbox-pipeline` and the changelog say what happens to a task with an old name; verification: read both.
