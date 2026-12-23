## 1. Tests first

- [x] 1.1 `tests/safari-browser/test_check_cli.py` covers the Examples "relative place that a shell would expand", "the home directory as the place" and "way back out of a missing directory", where bash and zsh read the printed command and git itself refuses the places that end in `.` or `..`; verification: all three fail before the hook changes.

## 2. Hook

- [x] 2.1 [after: 1.1] The user can name the place of the source checkout: `check-cli.sh` reads `~` as the home directory, writes other relative values with `./` in front, and asks for another place when the path goes from a missing directory to `.` or `..`; verification: `python3 tests/safari-browser/test_check_cli.py`.
