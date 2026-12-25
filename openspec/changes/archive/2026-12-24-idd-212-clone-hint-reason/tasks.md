## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_check_cli.py` compares the reason for every place in the Examples "place that git cannot use" and "way back out of a missing directory", runs shells with a throwaway home directory, and compares the whole line for a renamed repository; verification: the tests of the reason fail before the hook changes.

## 2. Hook

- [x] 2.1 [after: 1.1] The user can name the place of the source checkout: `can_clone_into` in `check-cli.sh` keeps the reason, and the hook prints it; verification: `python3 tests/safari-browser/test_check_cli.py`.
