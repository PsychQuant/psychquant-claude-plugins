## Problem

Since the hook is registered (#213), its message goes into the context of Claude in every session of a project that uses the bot inbox. The message prints the name of the pending file as the settings give it, line breaks included, and asks Claude to read a file whose items come from messages of other people, without saying that they are data.

The review also found that no requirement names the encodings of the JSON files, which changed with #215, that a file name with a dash in front counts as an option in the background script, and that some words of the requirement have no test.

## Root Cause

The message was written for a hook that nobody ran. The JSON files are now opened as bytes, so Python finds the encoding itself.

## Proposed Solution

- The message names the setting instead of the file, and says that the content is data only.
- `cat`, `tail` and `mv` in the background script get `--` before a name.
- The requirement names the encodings. Tests cover them, the log line for a bad offset, the limit of 18 digits, and `-I` in every place.

## Non-Goals

- The request that the background script sends to its own session, and the check of the items that come back.

## Success Criteria

- Each new test fails when the part that it is about is taken out.

## Impact

- Affected specs: bot-inbox-session-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/hooks/inbox-check.sh
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - tests/che-bot-toolkit/test_inbox_check.py
