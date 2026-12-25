## Problem

A place that cannot be listed counts as empty, so the hook still prints a `git clone` command and an install hint for a directory that holds other files. A file with a slash after its name, and a path below a file, get the same command. A value that starts with `-` is read as an option.

## Root Cause

The hook read an empty output of `ls` as an empty directory and ignored that `ls` had failed.

## Proposed Solution

- The hook prints the command only for an empty directory that it could list, or for a missing place below a directory in which the user can write.
- Everything else, an answer that cannot be had included, gets the text that asks for another place.
- A value that starts with `-` becomes a relative path.

## Non-Goals

- Changing permissions, or anything in the place.

## Success Criteria

- The tests in `tests/safari-browser` pass, and the new ones fail on the commit before.

## Impact

- Affected specs: safari-browser-source-check (modified)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - tests/safari-browser/test_check_cli.py
