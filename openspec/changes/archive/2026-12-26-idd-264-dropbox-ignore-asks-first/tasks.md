## 1. Tests first

- [x] 1.1 `tests/che-dropbox-ignore/test_dropbox_ignore.py`, one test for each Example of dropbox-ignore, with a temporary home folder; verification: they fail with the program of version 2.1.0.
- [x] 1.2 `tests/repo/test_allowed_tools.py` has the new rule; verification: it fails with the command of version 2.1.0.

## 2. Program

- [x] 2.1 [after: 1.1] `plugins/che-dropbox-ignore/Sources/main.swift` with `preview`, `mark` and `version`, `build.sh`, and the built program; verification: `python3 tests/che-dropbox-ignore/test_dropbox_ignore.py`.
- [x] 2.2 Remove `plugins/che-dropbox-ignore/hooks/hooks.json`; verification: the same test.

## 3. Command and documents

- [x] 3.1 [after: 2.1] `plugins/che-dropbox-ignore/commands/dropbox-ignore.md`: the command asks before it marks, and pre-approves `preview` only; verification: read it, and `python3 tests/repo/test_allowed_tools.py`.
- [x] 3.2 [after: 2.1] The changelog says how to find and remove marks of older versions, and the version goes up; the descriptions in `plugin.json`, `marketplace.json`, `MARKETPLACES.md`, `README.md` and `CLAUDE.md` say what the plugin does now; verification: the check of the marketplace and the same test.
- [x] 3.3 `.github/workflows/tests-macos.yml` runs the new tests; verification: the list of the job names them, and the loop of the job runs on this Mac.
