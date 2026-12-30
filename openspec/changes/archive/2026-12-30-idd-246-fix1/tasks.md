## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_ask_before_front.py`: `tab focus --foreground` in both ways to run the program, the tools that the server has, a program that the command looks up, and a long command of many words; verification: they fail with the hook before this change.
- [x] 1.2 `tests/safari-browser/test_guidance.py`: what the main skill says about a version without `--foreground`, and `--js` or `--native` in each example of `upload`; verification: they fail with the skill before this change.

## 2. Hook

- [x] 2.1 [after: 1.1] `ask-before-front.pl` and the matcher in `hooks.json` (requirement: The person is asked before Safari comes to the front); verification: `python3 tests/safari-browser/test_ask_before_front.py`.

## 3. Texts

- [x] 3.1 [after: 1.2] The main skill and the changelog, version 2.18.2 (requirement: The skills prefer a way that stays behind the person); verification: `python3 tests/safari-browser/test_guidance.py`.
