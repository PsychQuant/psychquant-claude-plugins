## 1. Test first

- [x] 1.1 `tests/repo/test_allowed_tools.py` covers every Example of the two requirements; verification: it fails with the files before this change.

## 2. Rules

- [x] 2.1 [after: 1.1] Pre-approved Bash commands are reviewed: the skills and commands pre-approve only what the requirement names, and the two guides for authors say how to write a rule; verification: `python3 tests/repo/test_allowed_tools.py`.
- [x] 2.2 [after: 2.1] A skill writes the command that it pre-approves: `batch-ocr` and `che-dropbox-ignore` write the command the way their rule does; verification: `python3 tests/repo/test_allowed_tools.py`, and the real CLI with every kind of command that the changed skills write.
