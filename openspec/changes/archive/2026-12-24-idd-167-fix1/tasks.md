## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_check_cli.py` covers the changed Examples; verification: the test of the clone command fails before the hook changes.

## 2. Hook

- [x] 2.1 [after: 1.1] The user can name the place of the source checkout: `check-cli.sh` prints the clone command when the directory holds no checkout; verification: `python3 tests/safari-browser/test_check_cli.py`.
