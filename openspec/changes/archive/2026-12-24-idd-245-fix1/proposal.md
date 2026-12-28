## Problem

The first review round of #245 found states in which a project ends up with two tasks, or the script says something that is not so:

- launchd still has a task with the old name, but its plist is gone: nothing named it.
- launchd does not end a task: the script said that it did, and deleted the plist.
- launchd refuses the new task: the plist of the new one stayed beside the old one, and both would load at the next login.
- A task that a person made for the same folder, with another program, was removed.

Also, `CLAUDE_PROJECT_DIR` in the environment of launchd won over the folder in the plist, no requirement said which name of a folder behind a link is shown, and some characters of a message end a line for some programs.

## Root Cause

The script looked at files only, not at what launchd has, and did not look at the result of `bootout`.

## Proposed Solution

- Ask launchd for the old name too, and ask it again after `bootout`, which names the task and not its plist.
- Take a task for one of the background check only when it starts `inbox-daemon.sh`.
- Start the script with `.`, which wins over the environment, and use the folder as the system names it.

## Non-Goals

- Finding a task under any other name without a plist: launchd does not tell its folder in a form that is meant for programs.

## Success Criteria

- Each state above has a test that fails before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/scripts/inbox-answer.py
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
