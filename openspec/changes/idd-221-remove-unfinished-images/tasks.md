## 1. Test first

- [x] 1.1 `tests/batch-ocr/test_resume.py` covers a stopped split that then fails, and the text of the commands; verification: they fail with the files before this change.

## 2. Script and commands

- [x] 2.1 [after: 1.1] A PDF is split as a whole, and The commands take the folder of the PDFs: `batch-ocr.sh`, the two commands and the skill; verification: `python3 tests/batch-ocr/test_resume.py`.
