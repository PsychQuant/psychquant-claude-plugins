## Problem

When `safari-browser` is not installed, the SessionStart hook prints a `git clone` command for the place of the source. When that place already holds other files, git refuses the command, and the install hint after it points to the same directory.

## Root Cause

The hook only asks whether the place holds `.git`. `git clone` also needs the directory to be missing or empty.

## Proposed Solution

- A place that holds something and is not a checkout gets its own text: there is no checkout, git cannot clone there, choose another or an empty directory and name it with `SAFARI_BROWSER_SOURCE_DIR`.
- The install hint then does not name the occupied directory.
- A missing or empty place keeps the command it has now.

## Non-Goals

- Changing, moving or deleting what is in the directory.

## Success Criteria

- The tests in `tests/safari-browser` pass, and the new one fails on the commit before.

## Impact

- Affected specs: safari-browser-source-check (modified)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - tests/safari-browser/test_check_cli.py
