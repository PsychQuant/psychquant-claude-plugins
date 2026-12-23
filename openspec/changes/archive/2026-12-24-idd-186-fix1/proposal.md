## Problem

The first review of the change for issues 187, 186 and 190 found that the hook of `che-things-mcp` no longer shows what `claude mcp add` prints when it succeeds. The hook showed it before, and no requirement says that it goes away.

## Root Cause

- The text is now read into a variable, for the message about a failure, and only that message used it.

## Proposed Solution

- The hook prints the text before it reports the registration, as before.

## Non-Goals

- The message about a failure does not change.

## Success Criteria

- `python3 tests/binary-install/test_update_commands.py` passes, and fails when the text of a success is not shown.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - tests/binary-install/test_update_commands.py
