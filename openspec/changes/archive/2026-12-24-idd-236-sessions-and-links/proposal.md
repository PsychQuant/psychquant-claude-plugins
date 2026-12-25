## Problem

- A symbolic link `<name>.md` that is made while `bestocr` reads the PDF, and leads to an empty file or to none, is replaced by the text.
- `/batch-ocr-status` takes the session with the largest name for the newest one. A name that a person chose, such as `retry`, sorts behind every date.
- Two runs in the same second get the same name. The second one stops and asks for another name, although nobody chose the first.

## Root Cause

The script looks for a link only before `bestocr` runs. The name of a session stood for its time, and was taken as unique.

## Proposed Solution

- Look for a link again before the text goes into its place.
- Take the time in the first line of each log.
- Put a number behind a name that the script chose itself.

## Non-Goals

- Values that `bestocr` does not accept, such as `--priority bogus`. `bestocr` looks at them when it starts with a PDF, and ends with the same status as for a failure. A copy of its lists in the script would refuse values that a later `bestocr` accepts. The log gives the reason of `bestocr` for each PDF, and the skill says so.

## Success Criteria

- The new tests fail with the script before this change.

## Impact

- Affected specs: batch-ocr-resume (modified)
- Affected code:
  - Modified:
    - plugins/batch-ocr/scripts/batch-ocr.sh
    - plugins/batch-ocr/commands/batch-ocr-status.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - plugins/batch-ocr/CHANGELOG.md
    - tests/batch-ocr/test_batch_ocr.py
    - tests/safari-browser/test_guidance.py
