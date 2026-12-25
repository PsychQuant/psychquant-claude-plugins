## 1. Tests first

- [x] 1.1 `tests/batch-ocr/test_batch_ocr.py` with links in place of `.batch-ocr`, a session and a log; verification: they fail before this change, but for the session, which was refused already.

## 2. Script and texts

- [x] 2.1 [after: 1.1] Each PDF of the folder is read once: `batch-ocr.sh`; verification: `python3 tests/batch-ocr/test_batch_ocr.py`.
- [x] 2.2 [after: 1.1] The commands take the folder of the PDFs: `/batch-ocr-status` looks for links; verification: the same test.
