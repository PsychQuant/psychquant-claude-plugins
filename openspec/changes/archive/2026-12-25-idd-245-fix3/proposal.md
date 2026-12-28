## Problem

The third review round of #245 found three gaps:

- The test for a task that a person made left out parts of its example: the locale ISO 8859-1, the second question for the state, and what the state counts.
- A plist whose label is not its file name is left alone, but the printed commands used the file name. `launchctl bootout` failed, `rm` deleted the plist, and the task stayed in launchd.
- No test read that the old name of a project is the one for the path that the person gives.

## Root Cause

launchd knows a task by the label in the plist. The commands took the name of the file for it.

## Proposed Solution

- Print the command with the label, and say which label the plist gives.
- Print only the deletion of the plist when the label belongs to the present task of this project or to another plist, so the commands never remove the task of somebody else.
- Keep an empty label, or one with a slash, out of the commands.
- Test the three gaps.

## Non-Goals

- A name of the project folder that holds a carriage return: the plist holds a line feed for it. This was so before #245 and has its own issue.

## Success Criteria

- The printed commands remove a task whose label is not the name of its plist, and no other.
- A changed copy of the script for each gap makes a test fail.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - tests/che-bot-toolkit/test_inbox_check.py
