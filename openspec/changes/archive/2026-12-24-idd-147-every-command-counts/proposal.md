## Problem

The third review of #147 found that the test of the `safari-browser` skills still passed when a command inside a line had no rule: it counted such a command only when its subcommand was on a list, so an unknown one looked like prose.

## Root Cause

The spec did not say what counts as a command, and the test guessed with a list of names.

## Proposed Solution

- Each `safari-browser` followed by a word, in a code block or between backticks, is a command. No list of names is used.
- A playbook has no other Bash entry. Entries for other tools are not affected.

## Non-Goals

- The rules of the skills.

## Success Criteria

- The test fails for an unknown subcommand at the start of a line, inside a line, in a substitution and between backticks, in the main skill and in a playbook.

## Impact

- Affected specs: skill-bash-preapproval (modified)
- Affected code:
  - New: (none)
  - Modified:
    - plugins/safari-browser/skills/CONTRIBUTING-PLAYBOOKS.md
    - tests/safari-browser/test_guidance.py
  - Removed: (none)
