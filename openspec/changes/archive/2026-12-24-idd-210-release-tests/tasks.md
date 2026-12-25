## 1. Tests

- [x] 1.1 `tests/safari-browser/test_check_cli.py`: the fake `codesign` names the signer only for `-dvv` and the installed program; verification: hooks changed to `codesign -dv` and to another file fail the test of the Example "the command that works", and passed it before.
- [x] 1.2 The hook tells about a newer release: `tests/safari-browser/test_check_cli.py` covers the Example "the repository has another name now"; verification: a hook that accepts only the current name of the repository fails it.
