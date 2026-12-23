## Problem

The review of the changes for issues 195, 193, 194 and 188 found small gaps.

- In a shell with `noclobber` the command for a first install cannot replace an old record. It then ends with an error although the binary is installed. The hook of `che-things-mcp` reports a failed install in the same way when the record cannot be written, and does not register the server.
- A signal to the background install of `cacher` can remove a file that an environment variable `tmp` of the user names.
- The specification promises more than the code does: that `cacher` and its record are always both old or both new, and that the lock always works.

## Root Cause

- The record is written with `>`, and its status is the status of the whole command.
- The function reads a variable that it has not set itself.

## Proposed Solution

- The record is written with `>|`, and a failure to write it does not count as a failed install.
- The function sets the variable first.
- The specification says what holds: a complete program, no record of a version that was not installed, and an install without the lock where there is none.

## Non-Goals

- A signal between the rename and the record can leave the old record beside the new program, as before. The next session then downloads the program again.

## Success Criteria

- The tests in `tests/binary-install` pass, and the new ones about the record fail on the commit before.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/agent-cacher/bin/cacher-mcp-wrapper.sh
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - tests/binary-install/test_wrappers.py
