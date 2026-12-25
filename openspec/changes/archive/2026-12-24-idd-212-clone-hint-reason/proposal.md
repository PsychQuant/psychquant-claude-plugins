## Problem

For `new/..`, `new/./browser` and similar values of `SAFARI_BROWSER_SOURCE_DIR`, where `new` does not exist, the hook says that something else is in that place or that it cannot be read or written. Nothing is there. The spec gives a reason that is true only for the paths that end in `.` or `..` (#212).

## Root Cause

The check of the place answers only yes or no, and every no gets the same text.

## Proposed Solution

- The check keeps the reason. A path that has `.` or `..` after a missing directory gets its own, unless the place above it is not usable either.
- The spec says what git does with both kinds of path.
- Two tests run a shell with a throwaway home directory, and the test of a renamed repository compares the whole line.

## Non-Goals

- A path with `#` for a zsh with the option `extendedglob`, which is off by default.

## Success Criteria

- The tests in `tests/safari-browser` pass, and those of the reason fail with the hook before this change.

## Impact

- Affected specs: safari-browser-source-check (modified)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - tests/safari-browser/test_check_cli.py
