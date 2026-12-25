## 1. Tests first

- [x] 1.1 `tests/binary-install/test_update_commands.py` checks the exit status and the output of the automatic install, the target path of `che-duckdb-mcp`, and the limit of the checksum requests; the signal test waits for the clean-up (Install and update commands replace the binary by rename; A failed download keeps the installed version and shows the reason; The version lookup follows a transferred repository); verification: the test of the automatic install fails on the commit before the hook changes.

## 2. Hook

- [x] 2.1 [after: 1.1] Installs that run without the user follow the same steps: the `che-things-mcp` hook prints the reason of a failed automatic install and ends with status 0, and prints nothing about its temporary file on success; verification: `python3 tests/binary-install/test_update_commands.py`.
