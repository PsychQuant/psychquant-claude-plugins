## 1. Fix

- [x] 1.1 The hook asks once a day whichever `stat` is first on PATH, names `self-update` only for a program with the signature of the releases, and takes an answer only from github.com; verified by the tests of `LatestRelease` in `tests/safari-browser/test_check_cli.py`, which fail on the commit before.
- [x] 1.2 A test shows that the hook calls the program only with `--version` when there is a newer release and leaves its file unchanged; verified by adding a call of `self-update` to the hook and seeing the test fail.
- [x] 1.3 `SKILL.md` says what the hook does without a network; verified by reading it against the requirement.
