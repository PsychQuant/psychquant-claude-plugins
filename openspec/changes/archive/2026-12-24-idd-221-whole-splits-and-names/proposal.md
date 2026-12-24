## Problem

`batch-ocr.sh` can end with status 0 while pages are missing, on the way that `/batch-ocr-resume` now opens:

- A PDF whose split ended early counts as split. Only the pages that are there get into its text.
- A PDF whose split failed is handed to the OCR in place of a page. When that works, the run counts as complete.
- A quotation mark in the name of a folder or a PDF, or a long name, stops `xargs`. No page runs.

## Root Cause

One image is taken as a sign of a whole split, the retry round is for pages but gets a PDF, and `xargs -I{}` reads quotation marks and has a limit for the length.

## Proposed Solution

- `pdftoppm` writes `split-*.png`. They become `page-*.png` when it has ended well.
- A failed split goes straight to the permanent failures.
- `xargs -0`, with the page as the last argument.
- The two commands tell Claude to put the folder in quotation marks.

## Non-Goals

- Pages that succeed only in the retry round (#231).
- Images of an early end from before this change: nothing tells them from a whole split.

## Success Criteria

- Each new test fails with the script before this change.

## Impact

- Affected specs: batch-ocr-resume (modified)
- Affected code:
  - Modified:
    - plugins/batch-ocr/scripts/batch-ocr.sh
    - plugins/batch-ocr/commands/batch-ocr.md
    - plugins/batch-ocr/commands/batch-ocr-resume.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - plugins/batch-ocr/CHANGELOG.md
    - tests/batch-ocr/test_resume.py
