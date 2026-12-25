## Problem

The review of the change for issues 200 and 196 found places where the text or a test says more than what holds.

- On a system without a `timeout` command, two tests leave out the half that needs one and do not say so.
- The specification says that a hook ends the child processes of a program. A process in another process group goes on running.
- Two changelogs say that the hook waits at most 2 seconds, which does not hold for a process that a program leaves behind.

## Root Cause

A signal to a process group reaches only the processes in it, and the limit applies to the program that the hook started.

## Proposed Solution

- The tests report the half they cannot run as skipped, prefer the `timeout` of macOS, and cover all combinations of the two signals.
- The specification and the changelogs say what the limit covers.

## Non-Goals

- A limit for processes in other process groups. Only a script that the user put there would start one.

## Success Criteria

- The tests in `tests/binary-install` pass.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-zotero-mcp/CHANGELOG.md
    - plugins/gifthub/CHANGELOG.md
    - tests/binary-install/test_update_commands.py
