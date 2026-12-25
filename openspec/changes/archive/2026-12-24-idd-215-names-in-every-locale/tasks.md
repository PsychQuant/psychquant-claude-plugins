## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` covers the two locales, and the hook with a name that starts with a dash; verification: they fail when `-X utf8` or `--` is taken out of a copy of the plugin.

## 2. Hook and scripts

- [x] 2.1 [after: 1.1] Text of the project is data: every call of Python gets `-X utf8`; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
