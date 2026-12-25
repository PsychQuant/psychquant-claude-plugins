## Problem

- The file that marks a running check is in `/tmp`, under a name that anybody can guess. Behind a symbolic link that another account put there, the script makes a file as the user.
- Two projects in folders with the same name share it, and one of them skips its check.
- When the file is left over and its number belongs to any living program, every check is skipped.

## Root Cause

A shared folder, the last part of the path as the name, and the number of a process as the sign that it still runs.

## Proposed Solution

- A file for each project in a folder of the user, named after the full path.
- A lock of the system on that open file (`flock`). The system drops it when the script ends in any way, so nothing has to be deleted or judged by its age. The session of Claude does not get it.

## Non-Goals

- The old file in `/tmp`: it is not read and not deleted. `inbox-install.sh install` ends the task of the old version before the new one starts.
- The name of the task of launchd, which also comes from the name of the folder: another name would hide the tasks that are installed.

## Success Criteria

- The tests start checks at the same time, and kill one.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
