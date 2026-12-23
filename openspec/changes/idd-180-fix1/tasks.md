## 1. Hooks

- [x] 1.1 The download is checked before it replaces the installed binary: the command of the five hooks takes only the last line for the status; verification: `python3 tests/binary-install/test_wrappers.py`.

## 2. Tests and specification

- [x] 2.1 The test with the settings of `~/.curlrc` installs version 1.0.0 before each shell; verification: it fails when the command does not rename the file under zsh.
- [x] 2.2 A hook offers only a newer version: tests for the standard input and for an answer with two versions; verification: they fail when `</dev/null` is removed from either hook, and when a hook reads the last version.
- [x] 2.3 The version lookup follows a transferred repository: the sentence about a missing latest version applies to a binary that reports its version; verification: `spectra validate idd-180-fix1`.
