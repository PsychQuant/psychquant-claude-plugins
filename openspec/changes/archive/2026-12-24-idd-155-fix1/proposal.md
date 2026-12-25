## Problem

Four statements about the release check did not hold in every case: the hook asked at every session when the `stat` of GNU coreutils comes first on PATH, it named `self-update` for a program signed with another certificate, which that command refuses, it took a release tag on any host for an answer, and no check covered that the hook leaves the program as it is.

## Root Cause

The hook relied on the `stat` that PATH finds, looked only at the kind of the signature and not at whose it is, and did not look at the address of the answer.

## Proposed Solution

- Read the time of the last question with the `stat` of macOS.
- Name `self-update` only for a program with the Developer ID signature of the releases.
- Take an answer only from an address of a release on github.com. A renamed repository still answers.

## Non-Goals

- The older comparison by file time, which also uses the `stat` that PATH finds.

## Success Criteria

- The tests in `tests/safari-browser` pass, and the new ones fail on the commit before.

## Impact

- Affected specs: safari-browser-release-check (modified)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - plugins/safari-browser/skills/safari-browser/SKILL.md
    - tests/safari-browser/test_check_cli.py
