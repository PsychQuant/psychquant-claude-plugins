## Problem

The second review of the change for issue 183 found that two Examples about all ten wrappers are not true for `agent-cacher`: with an empty home directory it installs two programs and sends requests for both. The tests put `cacher` into `~/.local/bin` first and so did not show it. No test had the server installed outside `~/bin`.

## Root Cause

- The Examples were extended from eight wrappers with one program each to ten, one of which has two.

## Proposed Solution

- The specification says what the tests do for `agent-cacher` in the Examples about all wrappers, and that a copy found elsewhere keeps only that program from being installed.
- An Example and a test for a server that is installed elsewhere.

## Non-Goals

- The wrappers do not change.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` passes, and fails when the wrapper starts `~/bin/cacher-mcp` in place of the copy it found.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - tests/binary-install/test_wrappers.py
    - plugins/agent-cacher/CHANGELOG.md
    - plugins/che-biblatex-mcp/CHANGELOG.md
