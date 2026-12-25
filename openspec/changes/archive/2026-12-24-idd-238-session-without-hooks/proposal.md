## Problem

- `inbox-install.sh` puts the folder of `claude` first in the PATH of the task. A `curl` or `security` in that folder would get the bot token.
- The hooks of the user run in the session of the background check, and Claude Code keeps a record of it on the disk. Both see messages of a group.
- An item can hold content of a `CLAUDE.md`, and the skill does not say so to the person who reviews it.
- Some places where a result or the log cannot be written are noticed too late, or an absolute path gets the folder of the project in front of it.

## Root Cause

The script looked up two programs on PATH that the system always has in one place. The test before a check resolved links with a function that drops what does not fit. `inbox-install.sh` took every path for a relative one.

## Proposed Solution

- `/usr/bin/curl` and `/usr/bin/security`. The tests run a copy of the script that names the fakes, so the script has no switch for it.
- `--settings '{"disableAllHooks": true}'` and `--no-session-persistence`, as the official reference of the command line and the page about hooks describe them.
- Follow a link step by step, and ask for a folder.
- Test the log before the task is installed.

## Non-Goals

- `python3` stays the one on PATH: it does not get the token, and macOS has none of its own without the developer tools.
- `CLAUDE.md` is still loaded: it says what the project is about.

## Success Criteria

- The new tests fail with the scripts before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/scripts/inbox-answer.py
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/skills/inbox-pipeline/SKILL.md
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
