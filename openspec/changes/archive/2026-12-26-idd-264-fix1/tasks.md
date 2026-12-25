## 1. Tests first

- [x] 1.1 `tests/che-dropbox-ignore/test_dropbox_ignore.py`: random names, names that join, the folder itself, a path that is too long, and the paths that fail; verification: they fail with the program before this change.

## 2. Program and documents

- [x] 2.1 [after: 1.1] `plugins/che-dropbox-ignore/Sources/main.swift`: compare paths by bytes, and take only paths as the preview writes them; build it; verification: `python3 tests/che-dropbox-ignore/test_dropbox_ignore.py`.
- [x] 2.2 The command shows all groups and takes names for data; the changelog says what is not known; verification: read both, and the same test.
