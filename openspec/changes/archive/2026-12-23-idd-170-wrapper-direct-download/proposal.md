## Problem

Eight wrappers ask `api.github.com` for the address of a release file before every install or update. GitHub allows 60 such requests an hour for each address when the caller has no login. When they are used up, a first install fails and an existing install stays at the old version, and the message only says that no download URL was found. The hooks of `che-duckdb-mcp`, `che-zotero-mcp` and `gifthub` spend requests of the same allowance at every session start.

## Root Cause

The wrapper searches the answer of the API for a download address. An answer with status 403 has none, `curl -sL` ends with status 0 for it, and its error output is thrown away, so a refused request, a missing network and a missing file look the same.

## Proposed Solution

The address of a release file follows from the repository, the version and the file name, and downloading it does not count against the API allowance. Each wrapper downloads `releases/download/v<version>/<asset>` and turns to the latest release only when the server answers 404. It checks the SHA-256 that the release publishes, replaces the binary by a rename, and names the reason when it cannot. The three hooks read the latest version from the redirect of `releases/latest`, as the other two already do.

## Non-Goals

- The plugin versions of `che-pixel-mcp`, `che-svg-mcp`, `che-xcode-mcp` and `che-zotero-mcp` have no release of the same number. Those wrappers go on installing the latest release.
- The place of the wrappers in `bin/` (issue 140).
- `che-biblatex-mcp`: its wrapper already downloads from the release address.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` and `python3 tests/binary-install/test_update_commands.py` pass, and the wrapper tests fail on the commit before this change.
- No wrapper of the eight and no hook of the five sends a request to `api.github.com`.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - New:
    - tests/binary-install/test_wrappers.py
  - Modified:
    - plugins/che-apple-notes-mcp/bin/che-apple-notes-mcp-wrapper.sh
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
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
