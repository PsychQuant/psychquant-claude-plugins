## Problem

- The SessionStart hooks of `che-zotero-mcp` and `gifthub` ask the installed program for its version without a time limit. When the program does not end, the start of the session waits for it.
- The other three hooks give up after 2 seconds. On a system with a `timeout` command they only send SIGTERM, so a program or a child process that ignores SIGTERM keeps the session waiting. The specification promises more than that.
- The specification says of the background install of `cacher` that its record never names a version that was not installed, whatever ends the install. An install that falls back to the latest release records the version it wanted.

## Root Cause

- The function with the limit was added to three hooks only.
- `timeout 2` sends SIGTERM, while the way without `timeout` ends the process group with SIGKILL.
- The sentence about the record was meant for an install that something interrupts.

## Proposed Solution

- The function takes the whole command, because `gfh` has `version` and not `--version`, and all five hooks use it.
- It calls `timeout -s KILL 2`. `timeout -k 1 2` was measured too: it does not end a child process that ignores SIGTERM when the program itself has ended.
- The specification names all five hooks, and limits the sentence about the record to an interrupted install.

## Non-Goals

- A program that ends and leaves a child process behind that still holds its output is not covered, as before.
- No version of a plugin changes.

## Success Criteria

- The tests in `tests/binary-install` pass, and the changed ones fail on the commit before.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
    - plugins/che-duckdb-mcp/hooks/check-duckdb.sh
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - plugins/che-zotero-mcp/hooks/check-zotero.sh
    - plugins/gifthub/hooks/session-start.sh
    - tests/binary-install/test_update_commands.py
