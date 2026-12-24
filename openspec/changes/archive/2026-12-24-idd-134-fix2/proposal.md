## Problem

The skill `safari-browser` says to use a fixed pause with a version that does not have `wait --jitter`. No requirement says so, and no test reads it.

## Root Cause

The requirement was written for the versions that have the option.

## Proposed Solution

- Say it in the requirement and in its example, and let the test read it.

## Non-Goals

- The text of the skill: it is right as it is.

## Success Criteria

- The test fails when the skill does not give the fixed pause for an older version.

## Impact

- Affected specs: safari-browser-pacing (modified)
- Affected code:
  - Modified:
    - tests/safari-browser/test_guidance.py
