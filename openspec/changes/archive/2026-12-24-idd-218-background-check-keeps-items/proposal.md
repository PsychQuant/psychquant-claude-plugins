## Problem

The background check of `che-bot-toolkit` loses and repeats work. New items replace items that nobody has reviewed. After items for a review it does not save its place, so the next check reads the same messages. Without new messages it leaves no trace, so the hook reminds the user more and more. The skill never empties the file of waiting items. The names of the Telegram tools are out of date. Messages of the group go into a session that is not told that they are data, and its answer is written without a check.

## Root Cause

The script takes one line of the answer and copies it. The file with the offset has two meanings, the last message and the time of the last check, and only one case writes it.

## Proposed Solution

- A small program, `inbox-answer.py`, finds the JSON in the answer, checks each field, and adds the items to those that wait. An answer that breaks a rule is refused as a whole and changes no file.
- The script writes the offset after every check that succeeds, and after the items are in place.
- The request and the skill say that messages are data, and use the present tool names. The skill pre-approves reading only.
- The skill reviews waiting items first and removes the reviewed ones.
- The skill tells the user to install the task again after an update.

## Non-Goals

- What the background session may do. The permissions of the user decide that.
- A limit for the number of waiting items.

## Success Criteria

- Each new test fails with the files before this change.

## Impact

- Affected specs: bot-inbox-background-check (new)
- Affected code:
  - New:
    - plugins/che-bot-toolkit/scripts/inbox-answer.py
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/skills/inbox-pipeline/SKILL.md
    - plugins/che-bot-toolkit/CHANGELOG.md
    - tests/che-bot-toolkit/test_inbox_check.py
