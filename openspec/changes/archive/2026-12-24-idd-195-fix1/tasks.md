## 1. Tests first

- [x] 1.1 `tests/binary-install/test_wrappers.py` covers the Examples about a record of an earlier install and a directory that cannot be locked, and the third session sends no request at all; verification: the first one fails before the hooks change.

## 2. Hooks and wrapper

- [x] 2.1 [after: 1.1] A first install by a hook gives the version that the wrapper wants: the record is written also with `noclobber`, and a record that cannot be written does not make the install a failure; verification: `python3 tests/binary-install/test_wrappers.py`.
- [x] 2.2 [after: 1.1] The wrapper of agent-cacher installs two programs: the background install removes only its own file; verification: `python3 tests/binary-install/test_wrappers.py`.
