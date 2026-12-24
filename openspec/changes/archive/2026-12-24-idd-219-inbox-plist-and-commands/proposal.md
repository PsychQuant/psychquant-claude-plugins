## Problem

`inbox-install.sh` of `che-bot-toolkit` puts the path of the project and the name of the log into XML and into the commands that it prints, as they are. With `&` or `<` in the path `launchctl` refuses the plist, a log name can add keys to it, and a printed command breaks at a space or runs a part of the path.

## Root Cause

The plist is a template in the script, and the commands are plain text.

## Proposed Solution

- `plistlib` of Python writes the plist, and `printf '%q'` writes the commands.
- The path of the project is made absolute, and `~/Library/LaunchAgents` is made when it is missing.
- `launchctl list <name>` tells whether the task is there. A search in the list took the task `ab` for `a`.
- `status` says when the plist names the script of another version of the plugin (#218).

## Non-Goals

- The name of the task. It stays as it is, so that installed tasks can still be removed.

## Success Criteria

- Each new test fails with the script before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
