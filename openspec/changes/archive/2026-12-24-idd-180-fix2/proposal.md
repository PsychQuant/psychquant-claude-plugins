## Problem

The second verification round of issues 180, 175 and 173 found three rare cases that the printed command handles worse than before the change. The installed binary stays in all of them.

- With `stderr = "-"` in `~/.curlrc`, a download that fails shows no error.
- With `cookie-jar = "-"` or `libcurl = "-"` there, a good download is refused.
- In a shell with `alias rm=trash`, the command stops at its new `rm -f`.

## Root Cause

The command reads the status from the standard output of `curl`, which settings can share with other text and with errors. It took the last line for the status and showed nothing when `curl` failed.

## Proposed Solution

The command writes the status as a line `HTTP <status>`, looks for the whole line `HTTP 200` anywhere in the output, and shows the output when the download fails. It calls `rm` and `grep` through `command`.

## Non-Goals

- Aliases for other programs, which the command used before.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` and `python3 tests/binary-install/test_update_commands.py` pass, and fail when one of the points above is undone.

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
    - tests/binary-install/test_wrappers.py
