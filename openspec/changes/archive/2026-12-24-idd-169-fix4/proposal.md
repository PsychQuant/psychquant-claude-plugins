## Problem

Three reviews in a row found sentences in the plugin `mcp-tcc` that give the permission to the wrong program through `--setup`, or that ask a project for entitlements it does not have. Each repair changed only the sentence that was named. The skills also let Claude run `codesign -d` and `sqlite3 -readonly -safe` without a question, and both can write a file; the second can run any program.

## Root Cause

The condition for `--setup` and the condition for entitlements were written again in each place, and one list of exceptions had to agree with the sentences that it was about.

## Proposed Solution

- List every sentence of the plugin about these subjects first, then change them together.
- Write who gets the permission of `--setup` in one place of each skill, and point to it.
- Delete the list of exceptions for signing. Each check says itself when it applies.
- Leave out the rules for `codesign`, `sqlite3` and `git status`, so that Claude Code decides whether to ask. Delete the exception for `mcp-tcc` in the test of the rules, and the narrower test in `tests/mcp-tcc`.

## Non-Goals

- Changing the pipeline of `harness-devtools`, which is in another repository.

## Success Criteria

- The tests in `tests/mcp-tcc` and `tests/repo` pass without an exception for this plugin, and taking a condition out of one of these sentences makes a test fail.

## Impact

- Affected specs: mcp-tcc-responsible-process (modified), skill-bash-preapproval (modified)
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
    - tests/repo/test_allowed_tools.py
