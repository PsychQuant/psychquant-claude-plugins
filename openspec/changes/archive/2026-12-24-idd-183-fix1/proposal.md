## Problem

The first review of the change for issue 183 found that no test notices when the wrapper of `agent-cacher` starts the command `cacher` in place of the server `cacher-mcp`. Two cases of the requirement had no test: only one of the two downloads fails, and an old session with neither program installed.

## Root Cause

- The tests install the same stand-in under both names, and look only at what it prints.

## Proposed Solution

- The stand-in writes down the name it ran under, and every start in these tests checks that it was the server.
- Examples and tests for the two missing cases. The wrapper does not change.
- The specification names the record of the server, and the README of `agent-cacher` gives the search order that the wrapper has.

## Non-Goals

- The behaviour of the wrappers does not change.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` passes, and fails when the wrapper starts `cacher`.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - tests/binary-install/test_wrappers.py
    - plugins/agent-cacher/README.md
