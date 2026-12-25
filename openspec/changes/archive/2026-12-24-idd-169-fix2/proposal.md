## Problem

The requirement about advice says that `--setup` always uses the permission of the server. In both reference programs the user can turn that off, and the setting wins.

## Root Cause

The setting that turns self-disclaim off was left out of the sentence.

## Proposed Solution

- Name the setting of the user as the one thing that wins over `--setup`, in the requirement, the skill and row E51.

## Non-Goals

- Any other change of the advice.

## Success Criteria

- The skill, the row and the requirement agree with `SelfDisclaim.decide` and `OwnGrants.decide`.

## Impact

- Affected specs: mcp-tcc-responsible-process (modified)
- Affected code:
  - Modified:
    - plugins/mcp-tcc/skills/tcc-instrument/SKILL.md
    - plugins/mcp-tcc/references/evidence.md
