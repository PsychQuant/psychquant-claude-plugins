## 1. Tests first

- [x] 1.1 `tests/che-dropbox-ignore/test_dropbox_ignore.py`: the refused paths with the flag too, and the two new sentences of the preview; verification: a program that checks nothing with the flag fails, and so does the program before this change.

## 2. Program and documents

- [x] 2.1 [after: 1.1] `plugins/che-dropbox-ignore/Sources/main.swift`: the two sentences; build it; verification: `python3 tests/che-dropbox-ignore/test_dropbox_ignore.py`.
- [x] 2.2 The command and the changelog: open sessions first, paths on two lines, and what is moved into a marked folder; verification: read them.
