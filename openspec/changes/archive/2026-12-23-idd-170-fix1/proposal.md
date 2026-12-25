## Problem

The first verification round of issue 170 found five defects in the wrappers and their tests.

- The wrapper of `che-latex-mcp` starts an empty path when its first download fails while another session finishes installing the binary. Before this issue it started that binary.
- Partial files older than one hour stay when `~/bin` is a symbolic link.
- When the path of the binary contains a backslash, or `shasum` does not run, the wrapper reports a checksum that does not match and refuses the download.
- With `fail` in `~/.curlrc` a missing file looks like any other error, and the wrapper does not turn to the latest release.
- No test checks that the latest release is downloaded from the address of its tag.

## Root Cause

The wrapper of `che-latex-mcp` picks the binary before the download and did not pick again in the branch that keeps an existing one. `find` does not enter a starting point that is a symbolic link. `shasum` marks a file name with a backslash by a backslash before the digest, and an empty digest was compared like any other.

## Proposed Solution

Each branch that goes on sets the binary to start. `find` gets the directory with a slash at its end. The digest is computed from standard input, and a digest that cannot be computed has a message of its own. The download turns `fail` off, and the reason keeps the first line of what `curl` says.

## Non-Goals

- An empty answer with status 200 and without a published checksum is installed, as before issue 170.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` passes, and its tests for the other session, a symbolic link, a backslash, `shasum` and `~/.curlrc` fail on the commit before this change.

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
