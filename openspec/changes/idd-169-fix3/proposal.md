## Problem

The skill `tcc-instrument` still sent a project that needs only Accessibility or Full Disk Access through the steps for Info.plist and entitlements, which it does not have, so it could not finish. The skill `tcc-diagnose` advised `--setup` without saying when that gives the permission to the terminal instead. What a server that switches to its own permission has to do was in no requirement, and the requirement about advice had no check. The script printed a path as it is, so a line break in it could look like another answer.

## Root Cause

The two new permissions were added to steps that were written for the other two, and the advice was only read, not tested.

## Proposed Solution

- State what differs in signing for such a project, and limit the minimum to the permissions it is for.
- Give the two conditions for advising `--setup`, and say that the result is not recorded.
- A requirement for a server that switches to its own permission; examples with tests for the advice.
- Print control characters of a path as text, and do not allow a skill to run every command without a question.

## Non-Goals

- Measuring whether a bare executable gets Accessibility by asking for it, or whether these permissions need an entitlement: both need a change of permissions or a signature.

## Success Criteria

- The tests in `tests/mcp-tcc` pass, and each way of breaking the script, the table or the skills that the review named makes them fail.

## Impact

- Affected specs: mcp-tcc-responsible-process (modified)
- Affected code:
  - Modified:
    - plugins/mcp-tcc/skills/tcc-diagnose/SKILL.md
    - plugins/mcp-tcc/skills/tcc-instrument/SKILL.md
    - plugins/mcp-tcc/references/evidence.md
    - plugins/mcp-tcc/scripts/responsible-process.swift
    - plugins/mcp-tcc/README.md
    - plugins/mcp-tcc/CLAUDE.md
    - plugins/mcp-tcc/CHANGELOG.md
    - tests/mcp-tcc/test_tcc.py
