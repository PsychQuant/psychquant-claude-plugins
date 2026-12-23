## Problem

The second verification round of issue 171 found one behaviour change the specification does not state and a failure whose reason does not reach the user.

- The installed file always gets mode 0755. Before issue 171 the mode followed the umask or the old file.
- When the automatic install of `che-things-mcp` fails, the hook prints the reason on standard output and ends with status 1. Claude Code passes on the output of a SessionStart hook only with status 0, so nobody sees the reason. On success the hook prints an extra line about its temporary file.
- One sentence about hooks without a latest version reads as if it held for all five hooks, and two requirements have no test.

## Root Cause

The specification said "executable" where the code sets a mode. The automatic install kept the exit status it had before the reason became part of the requirement, and its test read the output without the status.

## Proposed Solution

The specification states the mode. The automatic install collects the output of the command, prints it only on failure, and ends with status 0. The sentence names the hooks it is about. Tests cover the status, the limit of the checksum requests and the target path of `che-duckdb-mcp`.

## Non-Goals

- The mode of files that the wrappers install (issue 170).

## Success Criteria

- `python3 tests/binary-install/test_update_commands.py` passes, and its test of the automatic install fails on the commit before this change.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - tests/binary-install/test_update_commands.py
