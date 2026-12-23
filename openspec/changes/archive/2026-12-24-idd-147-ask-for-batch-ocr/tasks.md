## 1. Rules

- [x] 1.1 Pre-approved Bash commands are reviewed: `batch-ocr` pre-approves no Bash command, and the guides for authors say what counts; verification: `python3 tests/repo/test_allowed_tools.py` tries each rule in each form, and `python3 tests/safari-browser/test_guidance.py` compares steps and rules.
- [x] 1.2 A skill writes the command that it pre-approves: `/dropbox-ignore` shows the path in quotation marks; verification: the real CLI runs the command with a path that holds a space without a prompt.
