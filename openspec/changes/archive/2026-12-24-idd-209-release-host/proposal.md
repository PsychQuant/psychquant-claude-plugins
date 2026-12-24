## Problem

Five SessionStart hooks and ten wrappers read the latest version from a redirect and look only at the end of its address. A network that sends the request to a page of its own can end that address like a release. The hook then offers a version that does not exist, and the wrapper tries to download it.

## Root Cause

The match is `.*/releases/tag/v<version>`, so any site passes.

## Proposed Solution

All 15 files use the line that the hook of `safari-browser` has: only `https://github.com/<owner>/<repository>/releases/tag/v<version>` is an answer. The owner and the name are free, so a renamed or transferred repository still works.

## Non-Goals

- New versions of the plugins.
- Other ways in which these scripts talk to GitHub.

## Success Criteria

- The new tests pass, and fail with the scripts before this change. The tests of a transferred repository still pass.

## Impact

- Affected specs: plugin-binary-install (modified)
- Affected code:
  - Modified:
    - plugins/agent-cacher/bin/cacher-mcp-wrapper.sh
    - plugins/che-apple-notes-mcp/bin/che-apple-notes-mcp-wrapper.sh
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
    - plugins/che-biblatex-mcp/bin/che-biblatex-mcp-wrapper.sh
    - plugins/che-duckdb-mcp/bin/che-duckdb-mcp-wrapper.sh
    - plugins/che-duckdb-mcp/hooks/check-duckdb.sh
    - plugins/che-latex-mcp/bin/che-latex-mcp-wrapper.sh
    - plugins/che-pixel-mcp/bin/che-pixel-mcp-wrapper.sh
    - plugins/che-svg-mcp/bin/che-svg-mcp-wrapper.sh
    - plugins/che-things-mcp/bin/che-things-mcp-wrapper.sh
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - plugins/che-xcode-mcp/bin/che-xcode-mcp-wrapper.sh
    - plugins/che-zotero-mcp/bin/che-zotero-mcp-wrapper.sh
    - plugins/che-zotero-mcp/hooks/check-zotero.sh
    - plugins/gifthub/hooks/session-start.sh
    - tests/binary-install/test_update_commands.py
    - tests/binary-install/test_wrappers.py
