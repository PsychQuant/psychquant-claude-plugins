## 1. Tests first

- [x] 1.1 The wrapper of che-zotero-mcp installs the GPU code when it is missing: class `GPUCode` in `tests/binary-install/test_wrappers.py` with a missing file, a file, a link, a broken link, six failed installs, a directory that cannot be written, something put there meanwhile, a file left behind, and a replaced plugin; verification: they fail with the wrapper before this change.

## 2. Wrapper

- [x] 2.1 [after: 1.1] The wrapper of che-zotero-mcp installs the GPU code when it is missing, and names release 1.18.0; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.2 [after: 2.1] The wrappers download a release without the GitHub API, also with the second file there; verification: the Examples about all wrappers pass in the same file.
- [x] 2.3 [after: 2.1] The version of the plugin and the changelog; verification: `python3 .github/actions/check-marketplace/check_marketplace.py .`.
