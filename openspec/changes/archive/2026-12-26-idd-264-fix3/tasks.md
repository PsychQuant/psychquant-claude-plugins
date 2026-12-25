## 1. Tests first

- [x] 1.1 `tests/che-dropbox-ignore/test_dropbox_ignore.py`: one Dropbox place inside the other, and an old mark on the Dropbox folder itself; verification: they fail with the program before this change.

## 2. Program and documents

- [x] 2.1 [after: 1.1] `plugins/che-dropbox-ignore/Sources/main.swift`: walk up to the outermost Dropbox folder, and count the place itself; build it; verification: `python3 tests/che-dropbox-ignore/test_dropbox_ignore.py`.
- [x] 2.2 The command says which marks the preview shows; verification: read it.
