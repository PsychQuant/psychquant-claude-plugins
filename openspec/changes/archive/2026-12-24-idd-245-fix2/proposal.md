## Problem

The second review round of #245 found small gaps:

- The plist of a task held the link that a person installed it through. When the link led to another project later, the task checked that one, while `status` and `uninstall` took it for the task of the first.
- The daemon started by hand showed the path in the letter case that the person typed.
- A line break in the name of the folder cut the notification.
- A plist whose label is not its file name was deleted while launchd kept the task.
- The changelog and the skill said that the script names every task of another project, but it names those with the old name of this project only. The scenario said that no project has two tasks, but the task of a plist that is gone stays.

## Root Cause

The scripts took the path from bash, which keeps links or the typed letter case, not from the system. The notification is read line by line.

## Proposed Solution

- Take the path from the system (`/bin/pwd -P`). The old name still comes from the path that the person gives.
- Show a line break in the name as a space.
- Leave a task whose label is not the name of its plist.
- Correct the two texts and the scenario.

## Non-Goals

- A task that a person made, that starts `inbox-daemon.sh` for this project: it is a background check of this project, so the script replaces it.

## Success Criteria

- Each gap in the scripts has a test that fails before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified), bot-inbox-session-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/skills/inbox-pipeline/SKILL.md
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
