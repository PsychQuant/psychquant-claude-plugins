## Problem

With settings that lack the group or the repository, `inbox-daemon.sh` ends before it shortens its log, and launchd adds the message to the log every 10 minutes.

## Proposed Solution

Test the two settings after the log was shortened.

## Success Criteria

- The new case fails with the script before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - tests/che-bot-toolkit/test_inbox_check.py
