## 1. Tests first

- [x] 1.1 `tests/batch-ocr/test_resume.py` runs the command lines of the two commands with fakes of `pdftoppm` and `macdoc`; verification: it fails with the files before this change.

## 2. Commands and script

- [x] 2.1 [after: 1.1] The commands take the folder of the PDFs: `batch-ocr-resume.md`, `batch-ocr-status.md`, `batch-ocr.md`, the skill and the last line of `batch-ocr.sh`; verification: `python3 tests/batch-ocr/test_resume.py`.
