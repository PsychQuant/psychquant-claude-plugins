## 1. Tests first

- [x] 1.1 `tests/batch-ocr/test_batch_ocr.py` runs the script with a fake `bestocr`, and the two other tests get the forms that they missed; verification: they fail before this change.

## 2. Script, texts and list

- [x] 2.1 [after: 1.1] Each PDF of the folder is read once, bestocr is there before anything starts, The pages stay on this Mac, A PDF has all of its text or none, Files that are there do not change, and The commands take the folder of the PDFs: `batch-ocr.sh`, the three commands, the skill and the changelog. "A PDF is split as a whole" goes, because the script makes no images any more; verification: `python3 tests/batch-ocr/test_batch_ocr.py`.
- [x] 2.2 [after: 1.1] Pre-approved Bash commands are reviewed, and Pre-approved writes are reviewed: the reason for `batch-ocr`, and a path needs a folder; verification: `python3 tests/repo/test_allowed_tools.py`.
