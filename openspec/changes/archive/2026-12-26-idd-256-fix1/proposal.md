## Problem

The first review of issue 256 found a command that removes the task of another plist: when the plist with the old name is gone, the script did not ask whether another plist gives a task this name. It also found that a copy of a plist takes the task away from it, a sentence of the spec that disagrees with its own table, and wrong versions of the script that pass the tests.

## Root Cause

Whose a task is was decided in Python for a plist that is there, and a second time in the shell for one that is gone. The second one asked less.

## Proposed Solution

- The Python part decides this in both cases, and sends a last record, so that the shell knows when it was not read to the end.
- A plist whose label is its own name owns the task.
- The script says which task its commands leave.
- One test for each wrong version that the review named.

## Non-Goals

- What `launchctl list` prints. It is passed on as it is.

## Success Criteria

- The tests fail with the script of the first round and with each wrong version that the review named.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - tests/che-bot-toolkit/test_inbox_check.py
