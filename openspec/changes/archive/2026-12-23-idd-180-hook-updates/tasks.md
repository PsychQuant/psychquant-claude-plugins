## 1. Tests first

- [x] 1.1 `tests/binary-install/test_update_commands.py` covers the Examples about an older latest release, a program without a readable version, a broken `gfh` and a page in place of a download, and `tests/binary-install/test_wrappers.py` runs a hook and its command with the real `curl` and each setting; verification: they fail on the commit before the hooks change.

## 2. Hooks

- [x] 2.1 [after: 1.1] A hook offers only a newer version: the five hooks share one function, and read an installed version as three numbers; verification: `python3 tests/binary-install/test_update_commands.py`.
- [x] 2.2 [after: 1.1] The download is checked before it replaces the installed binary, and a failed download keeps the installed version and shows the reason: `set_release_command` works with the settings of the user, and refuses an unchecked file that is not a program; verification: `python3 tests/binary-install/test_wrappers.py`.
