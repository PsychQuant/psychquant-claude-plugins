## Problem

The review of #147 found that the arguments of `batch-ocr.sh` can end a process that uses a port, connect to any host, and write its log outside the folder of the PDF files. A rule for this script pre-approves all of that. The command text of `/dropbox-ignore` shows the path without quotation marks, so a path with a space reaches the program in two parts. The test for rules that fail tries each rule in one form only.

## Root Cause

The reviewed list made an exception for every program of a plugin. The test paired each rule with one form of the list.

## Proposed Solution

- `batch-ocr` pre-approves no Bash command. Its commands asked before, because their old rules matched nothing.
- The exception goes away: a program of the plugin is reviewed like any other command.
- `/dropbox-ignore` shows the path in quotation marks.
- The test tries every rule in every form, and a second test compares the steps of the `safari-browser` skills with their rules.

## Non-Goals

- `batch-ocr.sh` itself.

## Success Criteria

- `python3 tests/repo/test_allowed_tools.py` and `python3 tests/safari-browser/test_guidance.py` pass.

## Impact

- Affected specs: skill-bash-preapproval (modified)
- Affected code:
  - New: (none)
  - Modified:
    - docs/plugin-file-schemas.md
    - plugins/batch-ocr/commands/batch-ocr.md
    - plugins/batch-ocr/commands/batch-ocr-resume.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - plugins/che-dropbox-ignore/commands/dropbox-ignore.md
    - plugins/safari-browser/skills/CONTRIBUTING-PLAYBOOKS.md
    - tests/repo/test_allowed_tools.py
    - tests/safari-browser/test_guidance.py
  - Removed: (none)
