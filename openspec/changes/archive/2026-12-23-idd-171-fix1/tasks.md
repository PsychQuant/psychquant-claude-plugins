## 1. Tests first

- [x] 1.1 `tests/binary-install/test_update_commands.py` covers the five new Examples: a Chinese home directory, random home directories with a fixed seed, an unknown version, signals during the download, and a slow lookup; verification: the first four fail on the commit before the hooks change.

## 2. Hooks

- [x] 2.1 [after: 1.1] Install and update commands replace the binary by rename, the download is checked before it replaces the installed binary, and a failed download keeps the installed version and shows the reason: the shared function quotes in the C locale, the trap covers three signals, and a command without a version has no comparison; the version lookup follows a transferred repository and gives up after 5 seconds; verification: `python3 tests/binary-install/test_update_commands.py`.
