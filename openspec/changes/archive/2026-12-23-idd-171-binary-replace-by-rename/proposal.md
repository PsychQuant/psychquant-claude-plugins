## Problem

The SessionStart hooks of five plugins print a one-line command that updates the plugin's binary with `curl -o <installed file>`. When an older copy of the server is running, every server started from that file afterwards is killed by macOS (exit 137). An interrupted download leaves a truncated file (exit 126). The variant of `che-things-mcp` removes the file first, so a failed download leaves no binary at all (exit 127). Running the same command again does not repair the first case.

## Root Cause

The command changes the content of the installed file in place. The inode stays the same while a running process still maps it, and macOS keeps the code-signature information of the old content for that inode. The same write also destroys the old version before the new one is known to be complete.

## Proposed Solution

Each command downloads to a new file in the directory of the installed binary, compares its SHA-256 with the published value, and renames it over the installed path. A rename gives the path a new inode and happens only after every check passed, so neither the stale signature information nor a partial file can occur. The five hooks carry an identical copy of the function that builds the command, because each plugin is installed on its own. The automatic install of `che-things-mcp`, the development install of `gifthub` and two READMEs follow the same steps.

## Non-Goals

- The wrappers under `plugins/*/bin/` and the way they look up a release (issue 170).
- Plugin version numbers, the marketplace index and releases.
- Repairing an installation that an earlier command already broke: the next update repairs it.
- Protection against a replaced release: the checksum and the binary come from the same place.

## Success Criteria

- `tests/binary-install/test_update_commands.py` runs the commands the hooks print, in a temporary home directory with a fake `curl`, and passes for a normal update, a 404, an interrupted download, a wrong checksum and a release without a checksum.
- The same tests fail on the commit before this change.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
    - plugins/che-duckdb-mcp/hooks/check-duckdb.sh
    - plugins/che-duckdb-mcp/README.md
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - plugins/che-things-mcp/README.md
    - plugins/che-zotero-mcp/hooks/check-zotero.sh
    - plugins/gifthub/hooks/auto-install.sh
    - plugins/gifthub/hooks/session-start.sh
  - New:
    - tests/binary-install/test_update_commands.py
