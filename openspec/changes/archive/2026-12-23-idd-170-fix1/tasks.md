## 1. Tests first

- [x] 1.1 `tests/binary-install/test_wrappers.py` covers the five new Examples, a symbolic link in the test for leftovers, and the address of the latest release: curl configured to fail, unusual home directories, `shasum` that does not run, a copy that another session installed, and a certificate error; verification: they fail on the commit before the wrappers change, except the address of the latest release.

## 2. Wrappers

- [x] 2.1 [after: 1.1] The wrappers download a release without the GitHub API, a wrapper checks its download and replaces the binary by rename, and a wrapper whose download fails keeps the installed binary and names the reason: the eight wrappers turn `fail` off, clean behind a symbolic link, compute the digest from standard input and name a digest that cannot be computed, and the wrapper of `che-latex-mcp` starts the copy that another session installed; verification: `python3 tests/binary-install/test_wrappers.py`.
