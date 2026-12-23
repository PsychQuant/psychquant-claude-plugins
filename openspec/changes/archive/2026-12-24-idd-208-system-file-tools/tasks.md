## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_check_cli.py` covers the Example "GNU tools first on PATH" and `tests/che-bot-toolkit/test_inbox_check.py` the Example "hours since the last check"; verification: both fail with the hooks before this change.

## 2. Hooks

- [x] 2.1 [after: 1.1] File times are read with the tools of the system: `report_by_file_times` in `check-cli.sh` uses `/usr/bin/stat` and `/bin/date`; verification: `python3 tests/safari-browser/test_check_cli.py`.
- [x] 2.2 [after: 1.1] The hook tells how long ago the inbox was checked: the macOS branch of `inbox-check.sh` uses `/usr/bin/stat`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
