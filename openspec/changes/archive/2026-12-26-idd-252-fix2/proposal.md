## Problem

The spec and a comment in the script give a wrong reason for the binary format: that XML turns a carriage return into a line break when it is read. It is Python that does so when it writes XML. A wrong version of the script that uses XML for a project with a usual name passed the tests.

## Root Cause

The reason was taken from the rules of XML, not from the source of plistlib. The test put a control character into the name of the project each time.

## Proposed Solution

- Give the right reason in the spec and in the script, and an exact sentence in the changelog.
- Test a project with a usual name whose log and folder of `claude` hold a carriage return.

## Non-Goals

- A change of what the script does.

## Success Criteria

- The wrong version that the review named fails the tests.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
