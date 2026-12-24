## 1. Fix

- [x] 1.1 The advice keeps to its conditions: who gets the permission of `--setup` is in one place of each skill, and each check of an Info.plist or of entitlements says which projects it is for; verified by the tests of class `Advice` and the table on the issue.
- [x] 1.2 The responsible process is measured by a script that runs directly, so that its rule is like the others; verified by `tests/mcp-tcc` and `test_the_rule_for_a_program_of_the_plugin_is_the_command_in_the_text`.
- [x] 1.3 Pre-approved Bash commands are reviewed: `mcp-tcc` has no exception and no rule for `codesign`, `sqlite3` or `git status`; verified by `test_every_bash_rule_is_reviewed`.
- [x] 1.4 Claims lead to their evidence: row E57 has the measurements of the commands that can write a file.
