## Problem

The second verification round of issue 170 found that settings in `~/.curlrc` still break the wrappers, and that one test is weaker than its Example.

- With `fail-with-body` a missing file looks like any other error, so the wrapper does not turn to the latest release, and both requests for a checksum fail, so the binary is installed without a comparison.
- With `no-clobber` the download lands beside the file that the wrapper made, and every install ends with a checksum that does not match.
- With `remote-time` a new download looks years old, so another session can remove it as a leftover.
- With `verbose` the reason of a failed download is a line of the connection log.
- The test for status 429 does not check that the message names the status.

## Root Cause

The first fix turned off the one setting that had been reported. The stand-in for `curl` in the tests knows only that setting, so the tests could not show the others.

## Proposed Solution

The wrappers do not rely on what these settings change: they read the HTTP status also when `curl` ends with 22, remove the empty file before the download, do not take the time of the server, request checksums without `-f`, and pick the line of the error of `curl`. A new test runs the real `curl` against a server on the same machine with each setting.

## Non-Goals

- `~/.curlrc` is still read, because it can hold a proxy.
- The commands that the hooks print and the lookups of the hooks have the same weakness since before issue 170; another issue covers them.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` passes, and its test for the settings fails on the commit before this change for `fail-with-body`, `no-clobber`, `verbose` and `remote-time`.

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
