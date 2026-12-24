## 1. Tests and text

- [x] 1.1 Pre-approved Bash commands are reviewed: `tests/safari-browser/test_guidance.py` counts every command in the text and compares a playbook in both directions; verification: the test fails when a rule is taken away or added.
- [x] 1.2 A skill writes the command that it pre-approves: `/dropbox-ignore` shows the path in single quotation marks; verification: the real CLI runs the command without a prompt for a path with a space and a dollar sign.
