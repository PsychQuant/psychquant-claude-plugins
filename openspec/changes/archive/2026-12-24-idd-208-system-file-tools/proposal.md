## Problem

Two SessionStart hooks read file times with the `stat` and `date` that PATH finds first. With GNU coreutils there, the hook of `safari-browser` never says that the program is older than its source, and the hook of `che-bot-toolkit` prints an arithmetic error of bash in place of the hours since the last check.

## Root Cause

`stat -f` and `date -r` have another meaning in GNU coreutils. GNU `stat -f %m <file>` fails, but prints text about the file system first.

## Proposed Solution

Both hooks name the tools of the system: `/usr/bin/stat` and `/bin/date`.

## Non-Goals

- Registering the hook of `che-bot-toolkit`, which no `hooks.json` names (#213).
- The Linux branch of that hook, which already uses the options of GNU `stat`.
- `date` with only a format, which gives the same answer in both.

## Success Criteria

- The new tests pass, and fail with the hooks before this change.

## Impact

- Affected specs: safari-browser-source-check (modified), bot-inbox-session-check (new)
- Affected code:
  - New:
    - tests/che-bot-toolkit/test_inbox_check.py
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - plugins/che-bot-toolkit/hooks/inbox-check.sh
    - tests/safari-browser/test_check_cli.py
