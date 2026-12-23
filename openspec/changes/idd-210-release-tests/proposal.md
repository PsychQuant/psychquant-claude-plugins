## Problem

Two mistakes in the question about the latest release would pass the tests. The fake `codesign` names the signer whatever it is asked, although the real one does so only with `-dvv`, and only for the file it is asked about. And no test has a repository that was renamed, so a hook that accepts only the current name passes.

## Root Cause

The fake `codesign` ignores its arguments, and every fake answer of GitHub has one redirect, under the current name.

## Proposed Solution

- The fake `codesign` names the signer only for `-dvv` and the installed program.
- A new Example has a renamed and a transferred repository.

## Non-Goals

- Changing what the hook does.

## Success Criteria

- With `codesign -dv`, with another file, or with a match for the current name only, the hook passes the tests before this change and fails them after it.

## Impact

- Affected specs: safari-browser-release-check (modified)
- Affected code:
  - Modified:
    - tests/safari-browser/test_check_cli.py
