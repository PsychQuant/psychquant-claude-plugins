## Problem

The skill `safari-browser` gives a formula in Python for random pauses. More than a fifth of its pauses are exactly 2 seconds, there is no upper limit, and the command is not one that the skill allows without a question. The text gives hiding from a site as the reason.

## Root Cause

The CLI had no such pause when the section was written. It has one since v2.9.0.

## Proposed Solution

The section shows `safari-browser wait --jitter cauchy` with its bounds and options, and gives the load on the site as the reason.

## Non-Goals

- The other skills of the plugin.

## Success Criteria

- A test reads the section and finds the commands of the CLI and no formula.

## Impact

- Affected specs: safari-browser-pacing (new)
- Affected code:
  - Modified:
    - plugins/safari-browser/skills/safari-browser/SKILL.md
    - tests/safari-browser/test_guidance.py
