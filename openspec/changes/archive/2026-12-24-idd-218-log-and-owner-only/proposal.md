## Problem

The review of the background check found four things that no requirement says: the log is shortened at the start, the pending file is for its owner only, the skill writes the offset file when there are no new messages, and a title that ends with a line break is accepted. Shortening replaced the log, so what the script prints later was lost under launchd, which holds the old file open.

## Root Cause

The changes were made on the way to the other requirements, and `mv` puts another file in the place of the log.

## Proposed Solution

- State the four, and refuse a title with a line break at its end.
- Write the last lines into the same log.

## Non-Goals

- The tools that the session of the background check can use (#225).

## Success Criteria

- The new test of the log and the new cases fail with the files before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/scripts/inbox-answer.py
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
