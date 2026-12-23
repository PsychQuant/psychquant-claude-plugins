## 1. Hooks

- [x] 1.1 The download is checked before it replaces the installed binary: the command of the five hooks looks for the status as a line of its own, and shows the output of `curl` when the download fails; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 1.2 Install and update commands replace the binary by rename: an alias for `rm` or `grep` does not change the command; verification: `python3 tests/binary-install/test_update_commands.py`.

## 2. Tests

- [x] 2.1 The test of the settings that write to standard output covers `stderr`, `cookie-jar`, `libcurl` and a server that cannot be reached; verification: it fails when the command takes the last line for the status, and when it does not show the output of `curl`.
