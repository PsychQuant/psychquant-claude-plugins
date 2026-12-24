## Problem

In a locale that is not UTF-8, a file name with Chinese characters in the settings is not found, and the default name takes its place without a word (#215, found in the review). In ISO 8859-1 it was found before the files were read as bytes.

## Root Cause

Python now decodes the settings correctly, but it writes the name to its output in the character set of the locale. That fails, or it gives other bytes than those of the file name.

## Proposed Solution

- Every call of Python in the hook and in both scripts gets `-X utf8`.
- Tests run the hook and the scripts in ISO 8859-1 and Big5, and the hook with an offset file whose name starts with a dash.

## Non-Goals

- Other commands of the background script in such a locale, for example `grep` on the answer of its session.

## Success Criteria

- The new tests fail without `-X utf8`, and without `--` before the name of the offset file.

## Impact

- Affected specs: bot-inbox-session-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/hooks/inbox-check.sh
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - tests/che-bot-toolkit/test_inbox_check.py
