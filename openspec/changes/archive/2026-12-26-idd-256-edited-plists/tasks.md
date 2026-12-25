## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py`: one test for each new Example; the stand-in for launchd tells names apart by their bytes, and `printed()` finds a command in a sentence and gives the shell no programs; verification: they fail with the script before this change.

## 2. Script and documents

- [x] 2.1 [after: 1.1] Each project has its own task: `plugins/che-bot-toolkit/scripts/inbox-install.sh`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 2.1] The changelog says what changed, under `[Unreleased]`; verification: read it.
