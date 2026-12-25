## 1. Tests

- [x] 1.1 A wrapper checks its download and replaces the binary by rename: `tests/binary-install/test_wrappers.py` covers both kinds of Mach-O file and a page for the real `curl`; verification: they fail when a wrapper refuses either kind, or does not check the file of the latest release.
- [x] 1.2 The local server redirects only to paths it knows; verification: `python3 tests/binary-install/test_wrappers.py`.

## 2. Wrappers and specification

- [x] 2.1 A wrapper of a replaced plugin version leaves the installed binary as it is: the eight wrappers say that their copy of the plugin is no longer the installed one; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.2 The wrappers download a release without the GitHub API: the two scenarios name the wrappers they are about; verification: `spectra validate idd-181-fix1`.
- [x] 2.3 A wrapper whose download fails keeps the installed binary and names the reason: the list has the download that is not a program; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.4 `.claude/rules/plugin-versioning.md` says that the release of the binary comes first; verification: read the line.
