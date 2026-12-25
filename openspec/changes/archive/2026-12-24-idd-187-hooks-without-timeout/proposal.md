## Problem

Two hooks say less than they know, or something that is not true.

- The hooks of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp` read the installed version with `timeout`. Without that command they read nothing, never offer an update, and give no reason (issue 187).
- The hook of `che-things-mcp` prints that the binary is registered with Claude Code also when `claude mcp add` failed (issue 186).

## Root Cause

- macOS 26 and before have no `timeout`; the first version seen with one is 27. `che-duckdb-mcp` supports macOS 13 and later. A user has the command there only with a package such as coreutils.
- The hook discards the error and the exit status of `claude mcp add`.

## Proposed Solution

- One function in the three hooks asks for the version. Without `timeout` it uses `perl`, which macOS has: the alarm it sets stays in force for the program that takes its place.
- The hook reports the registration only when it succeeded, and otherwise shows what `claude` said and the command to register by hand.

## Non-Goals

- The hooks of `che-zotero-mcp` and `gifthub` have no time limit, and get none here.
- Version numbers of plugins, the marketplace and releases do not change.

## Success Criteria

- `python3 tests/binary-install/test_update_commands.py` passes, and the new tests fail on the commit before.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
    - plugins/che-duckdb-mcp/hooks/check-duckdb.sh
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - tests/binary-install/test_update_commands.py
