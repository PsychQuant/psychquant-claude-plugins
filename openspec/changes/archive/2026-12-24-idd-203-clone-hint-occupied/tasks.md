## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_check_cli.py` covers the Example "place with other files", and lets git run the printed command for a missing and an empty directory; verification: the new test fails before the hook changes.

## 2. Hook

- [x] 2.1 [after: 1.1] The user can name the place of the source checkout: `check-cli.sh` asks for another directory when the place is occupied by something that is not a checkout; verification: `python3 tests/safari-browser/test_check_cli.py`.
