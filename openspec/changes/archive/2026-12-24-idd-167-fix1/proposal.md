## Problem

The review of the change for issues 167 and 198 found two gaps.

- The clone command that the hook prints is quoted for a shell, also for the default place. The specification says so only for a named place.
- When the program is not installed and the directory exists but is no checkout, the hook tells the user to run `make install` there.

## Root Cause

The hook decided whether to print the clone command by looking for the directory, not for a checkout.

## Proposed Solution

- The hook prints the clone command whenever the directory holds no checkout.
- The specification states the command for both places.
- Two tests get stronger: the clone command covers every one of these places in a UTF-8 locale, and an empty variable is shown to compare with the default place.

## Non-Goals

- A linked worktree whose main repository has moved. It still counts as a checkout.

## Success Criteria

- The tests in `tests/safari-browser` pass, and the test of the clone command fails on the commit before.

## Impact

- Affected specs: safari-browser-source-check
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - tests/safari-browser/test_check_cli.py
