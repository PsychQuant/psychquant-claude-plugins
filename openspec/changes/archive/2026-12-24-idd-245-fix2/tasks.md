## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` with the folder in the plist after an installation through a link, the path in other letter case, line breaks in the name and another label; verification: they fail with the scripts before this change.

## 2. Scripts and texts

- [x] 2.1 [after: 1.1] Each project has its own task: `inbox-install.sh` and `inbox-daemon.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 1.1] The notification of `inbox-daemon.sh` shows the whole name; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.3 [after: 2.1] The skill `inbox-pipeline` and the changelog say which tasks of other projects the script names; verification: read both.
