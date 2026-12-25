## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_check_cli.py` covers the six Examples; verification: the tests of the variable fail before the hook changes.

## 2. Hook

- [x] 2.1 [after: 1.1] The user can name the place of the source checkout: `check-cli.sh` reads the variable, accepts `.git` as a file, says when a named place has no checkout, and quotes the directory in the clone command; verification: `python3 tests/safari-browser/test_check_cli.py`.

## 3. Documents

- [x] 3.1 [after: 2.1] The Troubleshooting part of `SKILL.md` names the variable; verification: `python3 tests/safari-browser/test_guidance.py`.
