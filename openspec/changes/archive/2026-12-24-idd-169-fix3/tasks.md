## 1. Fix

- [x] 1.1 The advice keeps to its conditions: a project that needs only Accessibility or Full Disk Access is signed and checked without Info.plist and entitlements, and `--setup` is advised only under its two conditions; verified by the tests of class `Advice`.
- [x] 1.2 A server switches to its own permission: the requirement states what the skill already asks for; verified by `test_what_a_server_that_switches_needs`.
- [x] 1.3 The responsible process is measured: a path is printed on one line, and no skill allows every command; verified by `test_a_line_break_in_the_path` and `test_swift_is_allowed_only_for_the_script`.
- [x] 1.4 Row E51 and the table of Step 2 say what a restricted host and a completed host permission do; verified by reading both against `SelfDisclaim.decide` and `OwnGrants.decide`.
