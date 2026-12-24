## Problem

The check of the list of reviewed writes accepts paths that name no folder, such as `Edit(?*)` and `Edit(a/../**)`. The list is empty, so nothing is approved now.

## Root Cause

The check looked only at the start of the path.

## Proposed Solution

- Each part of the path is a name, and only the end may be `/**`, `/*` or `/*` with an extension.
- The guide says the same, and that a path with one slash in front is not an absolute path.

## Success Criteria

- The test holds a list of forms that pass and of forms that do not.

## Impact

- Affected specs: skill-bash-preapproval (modified)
- Affected code:
  - Modified:
    - tests/repo/test_allowed_tools.py
    - docs/plugin-file-schemas.md
