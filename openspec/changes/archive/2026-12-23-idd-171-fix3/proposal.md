## Problem

The third verification round of issue 171 found that the hooks of `che-apple-notes-mcp` and `che-things-mcp` stop reporting an update when the latest release has a tag such as `v2.0.0-hotfix`. Before issue 171 they reported it. The specification does not say what counts as a version. Four sentences of the specification promise more than the code does or are not clear.

## Root Cause

The commands name the release `v<version>`, so the version lookup became strict, and the specification only said "a release tag".

## Proposed Solution

The specification defines a version as three numbers separated by dots with the tag `v<version>`, and treats every other tag as an unknown latest version. The two hooks that read the redirect accept only such a tag. The unclear sentences are corrected, and tests cover the tags of another form, the mode of the development install and the limit of the version lookup.

## Non-Goals

- Updates to a release with a tag of another form: no repository of these plugins uses one.
- The version lookup of `gifthub`, which cuts off the suffix of a tag (issue 170 replaces it).

## Success Criteria

- `python3 tests/binary-install/test_update_commands.py` passes, and its test for a redirect to a tag of another form fails on the commit before this change for the tag `2.0.0`.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - tests/binary-install/test_update_commands.py
