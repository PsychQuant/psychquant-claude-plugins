## Problem

Three problems of the SessionStart hooks that print, or run, the command which installs a binary.

- Four of the five hooks offer an update whenever the latest release is another version than the installed one. Shortly after a release, `releases/latest` can still name the one before it, and the hook then offers to replace the new version with the old one. The hook of `che-zotero-mcp` also takes the error text of a server without `--version` for a version, and so offers an update at every start (issue 180).
- With `fail-with-body` in `~/.curlrc` the command and both requests for a checksum fail. With `no-clobber` the download lands beside the file that the command made; without a checksum the empty file then replaces the binary, and the command reports success (issue 175).
- A `gfh` that no longer starts is shown as `gfh vunknown`, without a command (issue 173).

## Root Cause

The hooks compare versions for equality only. The command relies on `-f` and on writing into an existing file, and both are changed by settings of the user. An unreadable version was left out of the case that prints a command.

## Proposed Solution

- One function, the same in the five hooks, decides whether a version is newer. A version is read as three numbers with dots; anything else is no version.
- The requests for a checksum and the command do without `-f`. The command removes the empty file before the download and compares the HTTP status with 200. When there is no checksum it refuses a file that does not begin like a program, as the wrappers do since issue 179.
- The hook of `gifthub` says that a `gfh` without a readable version may be broken, and prints the install command.

## Non-Goals

- `~/.curlrc` is still read, because it can hold a proxy.
- The hook of `che-zotero-mcp` offers no update while its server does not report a version. The wrapper still installs the release that the plugin names.
- The other four hooks do not say that a binary may be broken: their wrappers replace it with the next version of the plugin.
- Version numbers of plugins, the marketplace and releases do not change.

## Success Criteria

- `python3 tests/binary-install/test_update_commands.py` and `python3 tests/binary-install/test_wrappers.py` pass, and the new tests fail on the commit before the hooks change.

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
