## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_check_cli.py` covers every Example of `safari-browser-release-check` without the network; verification: the tests fail with the hook of the commit before.

## 2. Hook

- [x] 2.1 [after: 1.1] The hook tells about a newer release: `check-cli.sh` prints one line with a command that works for the installed program; verification: `python3 tests/safari-browser/test_check_cli.py`.
- [x] 2.2 [after: 1.1] The question to GitHub is rare and short: `check-cli.sh` keeps the answer and the time of the question, and asks for 3 seconds at most; verification: `python3 tests/safari-browser/test_check_cli.py`.

## 3. Text

- [x] 3.1 The comment at the top of `check-cli.sh` and the skill's troubleshooting list say what the hook does now; verification: read both.
