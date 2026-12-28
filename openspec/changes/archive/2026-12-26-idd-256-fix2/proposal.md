## Problem

The devil's advocate in the review of issue 256 found two sentences of the script that can be false: that launchd has a task which it does not have, and that a task comes from a plist which only has the same label. A wrong version of the script that lets a broken plist own a task passed all tests.

## Root Cause

The sentences were written from the plists alone, without asking launchd, and stated a guess as a fact.

## Proposed Solution

- Ask launchd before the script speaks of its task, and say "may be" for what the script cannot know.
- One test for a broken plist beside another one with its name.

## Non-Goals

- States that are the same as before this issue: a changed copy that launchd loaded instead of the plist, a plist with a name in upper case, and a link that leads nowhere.

## Success Criteria

- The wrong version that the review named fails the tests.

## Impact

- Affected specs: bot-inbox-background-check (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - tests/che-bot-toolkit/test_inbox_check.py
