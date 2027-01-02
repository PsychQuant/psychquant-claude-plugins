## 1. Tests first

- [x] 1.1 The second line of the session start, the text of the question, `dialog save-pdf`, and what the skills say about 3.0.0; verification: they fail before this change.

## 2. Hooks

- [x] 2.1 [after: 1.1] `check-cli.sh` (requirement: The hook tells about a newer release); verification: `python3 tests/safari-browser/test_check_cli.py`.
- [x] 2.2 [after: 1.1] `ask-before-front.pl` (requirement: The person is asked before Safari comes to the front); verification: `python3 tests/safari-browser/test_ask_before_front.py`.

## 3. Texts

- [x] 3.1 [after: 1.1] The rules and the texts of the skills, the guide for playbooks and the changelog, version 2.19.0 (requirement: Pre-approved Bash commands are reviewed); verification: `python3 tests/safari-browser/test_guidance.py` and `python3 tests/repo/test_allowed_tools.py`.
