## 1. Tests first

- [x] 1.1 `tests/batch-ocr/test_resume.py` covers a split that ended early, one that was stopped, and names with quotation marks; verification: they fail with the script before this change.

## 2. Script and commands

- [x] 2.1 [after: 1.1] A PDF is split as a whole, and The commands take the folder of the PDFs: `batch-ocr.sh`, the two commands and the skill; verification: `python3 tests/batch-ocr/test_resume.py`.
