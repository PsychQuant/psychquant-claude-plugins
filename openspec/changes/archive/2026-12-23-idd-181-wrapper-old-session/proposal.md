## Problem

Four problems of the wrappers that start the binaries of eight plugins, all in the same few functions and tests.

- A session that was open while its plugin was updated still runs the wrapper of the old version. When its server connects again, that wrapper replaces the shared binary with the old one (issue 181).
- A network that answers every request with a page of its own and status 200 gets that page installed as the binary, and recorded as the wanted version (issue 179).
- Four plugins have version numbers that no release of their binary has. Their wrappers install the latest release instead and record a version that is not the installed one, so a later release of the binary is never installed (issue 176).
- The tests pass when a wrapper no longer follows redirects, which every download from GitHub needs. They also depend on whether a binary is in `/usr/local/bin`, and do not see a request to an `http` address (issue 177).

## Root Cause

A wrapper only compares the recorded version with its own, and both an old session and a user who went back to an older plugin see a newer binary. The download is judged by its status alone. The version of the plugin was taken for that of the binary. The stand-ins in the tests answer with the file at once.

## Proposed Solution

- A wrapper looks for the file `.orphaned_at` in the directory of its plugin. Claude Code writes it into the directory of a version that an update, a rollback or an uninstall replaced, and removes it when that version is installed again. With it the wrapper leaves an installed binary as it is; without it, it installs its version as before.
- A wrapper installs only a file that begins like a program.
- The wrappers of the four plugins name the release of their binary, as that of `che-latex-mcp` does.
- The stand-in for `curl` and the local server answer with a redirect first, the stand-in records every address, and the tests run copies of the scripts that do not look into `/usr/local/bin`.

## Alternatives considered

- Never replace a newer binary: a user who goes back to an older plugin would keep the newer binary, and the releases of one binary were numbered down once.
- One path for each version: macOS grants privacy permissions to a path, so every update would ask again, and the hooks and users who start `~/bin/<asset>` would lose it.

## Non-Goals

- Two installations of one plugin with different versions, for example for the user and for a project, are both in use and still replace each other's binary.
- Version numbers of plugins, the marketplace and releases do not change.
- The hooks are a separate change.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` and `python3 tests/binary-install/test_update_commands.py` pass, and the new tests fail on the commit before the wrappers change.
- The tests fail when any `-L` of a wrapper or a hook is removed.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-apple-notes-mcp/bin/che-apple-notes-mcp-wrapper.sh
    - plugins/che-duckdb-mcp/bin/che-duckdb-mcp-wrapper.sh
    - plugins/che-latex-mcp/bin/che-latex-mcp-wrapper.sh
    - plugins/che-pixel-mcp/bin/che-pixel-mcp-wrapper.sh
    - plugins/che-svg-mcp/bin/che-svg-mcp-wrapper.sh
    - plugins/che-things-mcp/bin/che-things-mcp-wrapper.sh
    - plugins/che-xcode-mcp/bin/che-xcode-mcp-wrapper.sh
    - plugins/che-zotero-mcp/bin/che-zotero-mcp-wrapper.sh
    - tests/binary-install/test_update_commands.py
    - tests/binary-install/test_wrappers.py
    - .claude/rules/plugin-versioning.md
