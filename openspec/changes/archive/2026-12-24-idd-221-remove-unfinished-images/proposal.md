## Problem

- A split that was stopped while it named the pages, and that fails in the next run, still gives a text with some of the pages. A later run without `--resume` then ends with status 0.
- The commands say to put the folder in single quotation marks. The shell then no longer changes `~` or `$HOME` in it.

## Root Cause

The images of the first try stay where they are. The sentence about quotation marks does not say how to write the path.

## Proposed Solution

- `batch-ocr.sh` deletes the images of a split that was not finished before it splits the PDF again.
- The commands say to write the full path first.
- The spec leaves out names that start with `.` or `-`, which the script never took.

## Success Criteria

- Each new test fails with the files before this change.

## Impact

- Affected specs: batch-ocr-resume (modified)
- Affected code:
  - Modified:
    - plugins/batch-ocr/scripts/batch-ocr.sh
    - plugins/batch-ocr/commands/batch-ocr.md
    - plugins/batch-ocr/commands/batch-ocr-resume.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - tests/batch-ocr/test_resume.py
