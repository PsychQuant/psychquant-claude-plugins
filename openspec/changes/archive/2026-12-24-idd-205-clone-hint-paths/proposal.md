## Problem

For a few values of `SAFARI_BROWSER_SOURCE_DIR` the hook prints a `git clone` command that cannot work. A shell expands `~`, `~name` and, in zsh, `=name`. For `new/..`, where `new` does not exist, git refuses and leaves an empty `new`. The text of the spec also leaves out that the user must be able to enter the directory.

## Root Cause

The hook knew only `~/` and a leading `-`, and `printf '%q'` of bash 3.2 does not quote a leading `~` or `=`. The search for the nearest thing that exists went past `.` and `..`.

## Proposed Solution

- `~` means the home directory, as `~/` does.
- Every other value that starts with neither `/` nor `.` gets `./` in front.
- A path that goes from a missing directory to `.` or `..` gets the text that asks for another place.
- The text of the spec names all three, and the permission to enter.

## Non-Goals

- Resolving `..` in a path. `new/../browser` works in git, but it leaves an empty `new`; the hook asks for another place.

## Success Criteria

- The tests in `tests/safari-browser` pass, and the new ones fail with the hook before this change.

## Impact

- Affected specs: safari-browser-source-check (modified)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - tests/safari-browser/test_check_cli.py
