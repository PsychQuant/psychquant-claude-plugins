## 1. Tests first

- [x] 1.1 `tests/binary-install/test_update_commands.py` covers the Example "redirect to a tag on another site" for the five hooks, and `tests/binary-install/test_wrappers.py` the Example "latest release on another site" for the ten wrappers; verification: both fail with the scripts before this change.

## 2. Scripts

- [x] 2.1 [after: 1.1] The version lookup follows a transferred repository: the five hooks accept only the address of a release on `https://github.com`; verification: `python3 tests/binary-install/test_update_commands.py`.
- [x] 2.2 [after: 1.1] The wrappers download a release without the GitHub API: the ten wrappers use the same line; verification: `python3 tests/binary-install/test_wrappers.py`.
