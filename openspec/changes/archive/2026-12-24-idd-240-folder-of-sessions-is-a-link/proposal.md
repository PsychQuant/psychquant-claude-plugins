## Problem

When `.batch-ocr` is a symbolic link, `batch-ocr.sh` writes the log and the texts of a run to where the link goes, outside of the folder of the PDFs. `/batch-ocr-status` reads through such a link.

## Root Cause

`mkdir -p` succeeds for a link to a folder, and nothing looked for one.

## Proposed Solution

- Stop with status 2 before anything is written, and say why.
- `/batch-ocr-status` looks for links first, with one command that only reads.

## Non-Goals

- A session that is a link: the script already refuses that name, because it makes each session with `mkdir`. The log is in a folder that the script just made.

## Success Criteria

- The new tests fail with the script before this change.

## Impact

- Affected specs: batch-ocr-resume (modified)
- Affected code:
  - Modified:
    - plugins/batch-ocr/scripts/batch-ocr.sh
    - plugins/batch-ocr/commands/batch-ocr-status.md
    - plugins/batch-ocr/commands/batch-ocr-resume.md
    - plugins/batch-ocr/commands/batch-ocr.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - plugins/batch-ocr/CHANGELOG.md
    - tests/batch-ocr/test_batch_ocr.py
