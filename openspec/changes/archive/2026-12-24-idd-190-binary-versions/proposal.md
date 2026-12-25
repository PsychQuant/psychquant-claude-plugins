## Problem

The wrappers of `che-duckdb-mcp` and `che-things-mcp` look for a release of the binary with the version number of the plugin. Versions 2.3.1 and 1.7.2 of the plugins came without a new binary: the wrapper gets a 404, installs the latest release in its place and records the number of the plugin (issue 190). A later release with that number would not reach these users.

## Root Cause

- Both wrappers read the wanted version from `plugin.json`. The number was the same as that of the release until now.

## Proposed Solution

- Both wrappers name the release in their own text, v2.3.0 and v1.7.1, as seven of the ten already do.
- A wrong record needs no step of its own: it differs from the wanted version, so the next start installs that version and records it.

## Non-Goals

- Version numbers of plugins, the marketplace and releases do not change.
- `che-apple-notes-mcp` keeps the version of its `plugin.json`, which has a release.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` passes, and fails when one of the two wrappers reads `plugin.json` again.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-duckdb-mcp/bin/che-duckdb-mcp-wrapper.sh
    - plugins/che-things-mcp/bin/che-things-mcp-wrapper.sh
    - tests/binary-install/test_wrappers.py
    - .claude/rules/plugin-versioning.md
