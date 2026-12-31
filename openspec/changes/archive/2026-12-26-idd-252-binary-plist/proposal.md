## Problem

When the name of the project folder holds a carriage return, `inbox-install.sh install` says that the task is installed, but the task looks in a folder that does not exist, so nobody checks the project. With another control character the script stops with an error of Python.

## Root Cause

The plist is written as XML. A reader of XML turns a carriage return into a line break, and XML has no place for most control characters.

## Proposed Solution

Write the plist in the binary format, which keeps every name. launchd reads it: a part of the plists of macOS itself has this format.

## Non-Goals

- A test with the real launchd.
- Tasks that are installed already. They work, or `install` replaces them.

## Success Criteria

- One test with the names in the folder of the project, the log and the folder of `claude`, which fails with the script before this change.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
