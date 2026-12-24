## Problem

With the right names, the rules let Claude replace the checklist of a to-do, overwrite a note with its attachments, merge entries of a library or upload a file without a question. The test looked for `delete` and `remove` in the name of a tool, and these have other names.

## Root Cause

The name of a tool does not say all that it can do. `zotero_find_duplicates` also merges.

## Proposed Solution

- The test holds a list of reviewed tools, as `tests/repo/test_allowed_tools.py` does for Bash. The list holds only tools that read, show, or add something new.
- The three skills pre-approve those only. Before this branch no rule matched, so Claude Code asked for each tool: a user gets fewer questions than before in any case.

## Non-Goals

- `mcp__plugin_che-duckdb-mcp_duckdb__*` (#226).

## Success Criteria

- The test fails with the skills before this change.

## Impact

- Affected specs: skill-files (modified)
- Affected code:
  - Modified:
    - tests/repo/test_skills.py
    - plugins/che-things-mcp
    - plugins/che-apple-notes-mcp
    - plugins/che-zotero-mcp
    - plugins/che-creative-suite
    - docs/plugin-file-schemas.md
