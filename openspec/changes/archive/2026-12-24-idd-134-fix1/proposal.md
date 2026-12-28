## Problem

The skill `safari-browser` says that `wait --jitter` needs v2.9.0. The option is in v2.7.0 already, so a person with v2.7.0 or v2.8.0 would do without it.

## Root Cause

The changelog of v2.9.0 lists the option, but under the entry of v2.7.0.

## Proposed Solution

- Name v2.7.0 in the skill, the requirement and the test.

## Non-Goals

- Other parts of the section.

## Success Criteria

- The source at the tag v2.7.0 has the option and its parameters, that at v2.6.0 does not, and the skill names v2.7.0.

## Impact

- Affected specs: safari-browser-pacing (modified)
- Affected code:
  - Modified:
    - plugins/safari-browser/skills/safari-browser/SKILL.md
    - tests/safari-browser/test_guidance.py
