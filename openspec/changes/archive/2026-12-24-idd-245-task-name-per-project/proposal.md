## Problem

- The task of launchd is named after the last part of the path. Of two projects in folders with the same name, the one installed later takes the place of the other; `status` and `uninstall` of one speak of the task of the other.
- The number of the group, the repository, the members and the name of the project are arguments of programs. Every account of the Mac can list these.

## Root Cause

The name of the folder stands for the project, and arguments were the shortest way to hand text to a program.

## Proposed Solution

- The name of the task holds the hash of the full path, as the lock does. A task with an old name is recognized by the folder in its plist: that of the same project goes after the new one is loaded, others stay and are named.
- The settings go to `claude`, `inbox-answer.py` and `osascript` through an input, and the task starts the script in the folder of the project without its path.

## Non-Goals

- A path that a person types, and the names of files in the settings, which `touch`, `chmod` and `tail` take as arguments only.
- Removing a task whose project cannot be told, or whose folder is gone: the folder can be on a disk that is not connected.

## Success Criteria

- Tests with a stand-in for launchd install projects with the same name and tasks of older versions, and record the arguments of every program that a check starts.

## Impact

- Affected specs: bot-inbox-background-check (modified), bot-inbox-session-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/scripts/inbox-answer.py
    - plugins/che-bot-toolkit/skills/inbox-pipeline/SKILL.md
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
