## 1. Tests first

- [x] 1.1 `tests/batch-ocr/test_batch_ocr.py` with a link that comes during the run, three runs in one second and the text of the command; verification: they fail before this change.

## 2. Script and texts

- [x] 2.1 [after: 1.1] Files that are there do not change, and Each PDF of the folder is read once: `batch-ocr.sh`; verification: `python3 tests/batch-ocr/test_batch_ocr.py`.
- [x] 2.2 [after: 1.1] The commands take the folder of the PDFs: `/batch-ocr-status` takes the newest session by its time; verification: the same test.
- [x] 2.3 The reader of commands in `tests/safari-browser/test_guidance.py` goes on without `>` only from a paragraph; verification: `python3 tests/safari-browser/test_guidance.py`.
