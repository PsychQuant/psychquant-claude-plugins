## 1. Tests first

- [x] 1.1 `tests/binary-install/test_wrappers.py` runs the real `curl` against a local server with each setting of the new Example, and checks the status in the message for 429; verification: the new test fails on the commit before the wrappers change.

## 2. Wrappers

- [x] 2.1 [after: 1.1] The wrappers download a release without the GitHub API: the eight wrappers read the status when `curl` ends with 22, remove the empty file before a download, do not take the time of the server, request checksums without `-f`, and print the line of the error of `curl`; verification: `python3 tests/binary-install/test_wrappers.py`.
