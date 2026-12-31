## Problem

`inbox-install.sh` is wrong in four rare cases, three of which need a plist that somebody edited by hand: a NUL in the folder of a binary plist lets `uninstall` remove the task of another project; a label that differs from the name of the plist only in letter case or Unicode form, and a label that was changed after launchd took the plist, get commands that leave the task; and a line break in a name adds a line to the output that can look like a command.

## Root Cause

The script reads the records of its Python part up to a NUL, asks only whether a file with a name is there, and prints names as they are.

## Proposed Solution

- A folder with a NUL is one that cannot be read.
- The Python part decides which tasks belong to a plist: it compares files, not names, and reads the labels of the other plists.
- The commands name the task that launchd has.
- Names in the text have no control characters.

## Non-Goals

- A test with the real launchd.

## Success Criteria

- One test for each case, which fails with the script before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
