## 1. Tests first

- [x] 1.1 `tests/che-dropbox-ignore/test_dropbox_ignore.py`: marked folders with other names, a path that is listed twice, and what the preview says when it could not read a folder; verification: they fail with the program before this change.

## 2. Program and documents

- [x] 2.1 [after: 1.1] `plugins/che-dropbox-ignore/Sources/main.swift`: each path alone on its line, and marks on the given folder and around it; build it; verification: `python3 tests/che-dropbox-ignore/test_dropbox_ignore.py`.
- [x] 2.2 The command, the changelog and the descriptions say what the second review asked for; verification: read them, and the same test.
