## Problem

The review of issue 252 named a wrong version of the script that passes the tests: one that looks only at the name of the project folder to choose the format. The changelog promised more than the script does for a line break at the end of a name.

## Root Cause

The test put the names in three places at once, and no test looked at the format for a usual name.

## Proposed Solution

- The test of the plist with usual names checks the format too.
- The changelog says what still does not work, and who has to install again.

## Non-Goals

- A line break at the end of the name of a folder. It is issue 269.

## Success Criteria

- The wrong version that the review named fails the tests.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
