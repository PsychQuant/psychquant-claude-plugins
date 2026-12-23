## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_check_cli.py` covers the Examples "place that git cannot use", where git itself has to refuse each place, and "place that starts with a dash"; verification: both fail before the hook changes.

## 2. Hook

- [x] 2.1 [after: 1.1] The user can name the place of the source checkout: `check-cli.sh` prints the clone command only for a place that git can clone into, and reads a value that starts with `-` as a relative path; verification: `python3 tests/safari-browser/test_check_cli.py`.
