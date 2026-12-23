## Problem

The first verification round of issues 180, 175 and 173 found no way to lose or to wrongly replace a binary, and these gaps.

- The specification still says that a hook without a latest version prints no update command and reports the installed version. A broken `gfh` has no version to report, and its hook prints the install command.
- The test with the settings of `~/.curlrc` starts the run under zsh from the binary that the run under bash has already updated, so a command that installs nothing under zsh passes.
- No test fails when `CheZoteroMCP` and `gfh` get the standard input of the hook, or when a hook reads the last instead of the first version in an answer.
- With `dump-header = "-"` in `~/.curlrc`, and with other settings that make `curl` write to standard output, the printed command takes that text for a part of the status and refuses a good download.

## Root Cause

The command compares everything that `curl` writes to standard output with `200`. The other gaps are in the specification and in the tests.

## Proposed Solution

The command compares only the last line, as the wrappers do. The sentence in the specification applies to a binary that reports its version. The test installs version 1.0.0 before each run, and two more tests cover the standard input and an answer with two versions.

## Non-Goals

- A build with a suffix, such as 2.0.0-beta.1, counts as version 2.0.0. Releases have three numbers only.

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
