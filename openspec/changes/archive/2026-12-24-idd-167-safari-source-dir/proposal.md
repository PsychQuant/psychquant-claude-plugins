## Problem

The SessionStart hook of `safari-browser` says when the installed program is behind its source. It looks for the source checkout in one fixed place. When the checkout is somewhere else, the hook skips the comparison and says nothing.

## Root Cause

The place is a constant, and a missing checkout there is treated as "this user does not build the program", which is right for the default place only.

## Proposed Solution

- The environment variable `SAFARI_BROWSER_SOURCE_DIR` names the place. Without it nothing changes.
- When the variable is set and there is no checkout, the hook says that it did not compare.
- A linked worktree, where `.git` is a file, counts as a checkout.

## Non-Goals

- An offer to build a newer program, and an update notice for users without a checkout.

## Success Criteria

- The tests in `tests/safari-browser` pass, and the new ones fail on the commit before.

## Impact

- Affected specs: safari-browser-source-check (new)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - plugins/safari-browser/skills/safari-browser/SKILL.md
    - tests/safari-browser/test_check_cli.py
