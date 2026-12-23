## Problem

Some advice of the plugin `mcp-tcc` was stronger than its evidence or could not be followed: it left out when a background session can show a dialog, when a server uses its own permission in any case, and that macOS refuses a bare executable in the list for Accessibility. One skill did not say that nobody has seen the result for Full Disk Access. Three changes of behaviour were in no requirement, and two tests were too loose.

## Root Cause

Sources were summarized without their conditions, and the requirements covered only the script and the table.

## Proposed Solution

- Say the conditions, with rows E54 to E56 for them, and send the two new permissions only to steps that have evidence for them.
- State in the requirements what the skills advise, and which command they may run without a question.
- Compare the path of the responsible process in the test, and test a negative number alone.

## Non-Goals

- Measuring how a bare executable gets into the lists, or the result for Full Disk Access: both need a change of permissions.

## Success Criteria

- The tests in `tests/mcp-tcc` pass, and each way of breaking the script, the table or the skills that the review named makes them fail.

## Impact

- Affected specs: mcp-tcc-responsible-process (modified)
- Affected code:
  - Modified:
    - plugins/mcp-tcc/skills/tcc-diagnose/SKILL.md
    - plugins/mcp-tcc/skills/tcc-instrument/SKILL.md
    - plugins/mcp-tcc/references/evidence.md
    - plugins/mcp-tcc/CHANGELOG.md
    - tests/mcp-tcc/test_tcc.py
