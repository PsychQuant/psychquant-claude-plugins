## 1. Tests first

- [x] 1.1 `tests/binary-install/test_update_commands.py` runs the hooks with tags of another form and checks the limit of the version lookup and the mode of the development install (Install and update commands replace the binary by rename; A failed download keeps the installed version and shows the reason; Installs that run without the user follow the same steps); verification: the redirect to the tag `2.0.0` fails on the commit before the hooks change.

## 2. Hooks

- [x] 2.1 [after: 1.1] The version lookup follows a transferred repository, and the download is checked before it replaces the installed binary: `che-apple-notes-mcp` and `che-things-mcp` accept only a tag of the form `v<version>`; verification: `python3 tests/binary-install/test_update_commands.py`.
