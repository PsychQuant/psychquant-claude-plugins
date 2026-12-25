## Problem

- The test before a check lets two kinds of files pass that cannot be written: an offset file whose name is too long, after which every check adds the same items again, and a pending file that is locked, after which every check reads the same messages and opens a session.
- `CLAUDE_CODE_DISABLE_FILE_MENTIONS` is in front of the command, where the settings of the user win over it.
- The reminder of waiting items does not name the skill, so its Step 0 can be missed.

## Root Cause

"Is not there" and "cannot be there" look the same to `os.path.exists`, and the permissions of the folder do not tell whether one file in it is locked.

## Proposed Solution

- Take only "no such file" for a new file, and ask macOS whether the pending file can be deleted or replaced.
- Set the variable in `--settings`, as the other two.
- Name the skill in the reminder.

## Non-Goals

- A folder in which files can only be added (`chflags uappnd` on the folder) and a full disk: the write itself still fails there, and the log says so.

## Success Criteria

- The new tests fail with the scripts before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified), bot-inbox-session-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-answer.py
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/hooks/inbox-check.sh
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
