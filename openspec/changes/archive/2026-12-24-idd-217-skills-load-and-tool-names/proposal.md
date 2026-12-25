## Problem

The skill `task-management` of `che-things-mcp` never loads, because its file is not called `SKILL.md`. Its rules in `allowed-tools`, and those of `che-apple-notes-mcp` and `che-zotero-mcp`, name tools that do not exist, so Claude Code asks for each tool. `che-creative-suite` names the tools of two other plugins in the same old way.

## Root Cause

Claude Code loads `skills/<name>/SKILL.md` only, and calls the tools of a plugin `mcp__plugin_<plugin>_<server>__<tool>`. It reports neither a wrong file name nor a rule that matches nothing.

## Proposed Solution

- Rename the file, and correct the names in the four plugins.
- Leave out the tools that delete, empty the Trash, or change a key or the configuration. Their rules matched nothing before, and with the right names Claude would delete without a question.
- A test for the whole repository finds both mistakes. The guide for authors names the rules.

## Non-Goals

- The key `allowed-tools` in the file of an agent, which Claude Code does not read.

## Success Criteria

- The test fails with the files before this change.
- Claude Code lists the skill, and the tools of the plugin under the names in the rules.

## Impact

- Affected specs: skill-files (new)
- Affected code:
  - New:
    - tests/repo/test_skills.py
  - Modified:
    - plugins/che-things-mcp
    - plugins/che-apple-notes-mcp
    - plugins/che-zotero-mcp
    - plugins/che-creative-suite
    - docs/plugin-file-schemas.md
