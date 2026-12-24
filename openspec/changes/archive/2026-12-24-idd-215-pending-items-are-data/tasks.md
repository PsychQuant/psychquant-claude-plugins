## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` covers the new Examples; verification: each fails when the part that it is about is taken out of a copy of the plugin.

## 2. Hook and script

- [x] 2.1 [after: 1.1] Items that wait for a review are data: the message of `inbox-check.sh` names the setting and says that the content is data only; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 1.1] Text of the project is data: `inbox-daemon.sh` ends the options before each name; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
