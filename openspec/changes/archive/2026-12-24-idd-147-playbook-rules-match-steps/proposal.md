## Problem

The second review of #147 found two gaps in the test that compares the steps of the `safari-browser` skills with their rules: it saw only commands at the start of a line in a code block, and it accepted a rule in a playbook that no step uses. `/dropbox-ignore` showed the path in double quotation marks, where the shell still replaces `$` and backticks in a folder name.

## Root Cause

The test looked at the beginning of a line only, and compared in one direction.

## Proposed Solution

- The test counts each `safari-browser` command in the text, and compares a playbook in both directions.
- `/dropbox-ignore` shows the path in single quotation marks.
- `safari-google-fill` writes `safari-browser dialog list` in full.

## Non-Goals

- Other rules.

## Success Criteria

- The test fails when a rule is missing for a command inside a line, and when a playbook has a rule that no step uses.

## Impact

- Affected specs: skill-bash-preapproval (modified)
- Affected code:
  - New: (none)
  - Modified:
    - plugins/che-dropbox-ignore/commands/dropbox-ignore.md
    - plugins/safari-browser/skills/safari-google-fill/SKILL.md
    - tests/repo/test_allowed_tools.py
    - tests/safari-browser/test_guidance.py
  - Removed: (none)
