## Problem

`/batch-ocr-resume` never works as its text says. It hands a session id, or nothing, to `batch-ocr.sh --resume`, and the script needs the folder of the PDFs. `/batch-ocr-status` asks for a session id only, too.

## Root Cause

A session is kept in the folder of the PDFs, so its id does not tell where it is, and nothing keeps the last session. The script does not need the session: a page that has no text file is a page to do.

## Proposed Solution

- Both commands take the folder of the PDFs. The state also takes a session id after it.
- The last line of the script names the folder.

## Non-Goals

- `macdoc ocr`, which new versions of macdoc no longer have (#228).
- Pages that succeed only in the retry round of the script (#231).

## Success Criteria

- The command line of `/batch-ocr-resume` runs only the pages that failed, and merges the PDF again.

## Impact

- Affected specs: batch-ocr-resume (new)
- Affected code:
  - New:
    - tests/batch-ocr/test_resume.py
  - Modified:
    - plugins/batch-ocr/commands/batch-ocr-resume.md
    - plugins/batch-ocr/commands/batch-ocr-status.md
    - plugins/batch-ocr/commands/batch-ocr.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - plugins/batch-ocr/scripts/batch-ocr.sh
    - plugins/batch-ocr/CHANGELOG.md
