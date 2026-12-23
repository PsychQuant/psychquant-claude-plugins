## Why

The SessionStart hook of the plugin `safari-browser` compares the installed program only with a source checkout. Someone without a checkout never learns that there is a newer release.

## What Changes

- The hook asks GitHub for the latest release once a day at most, for 3 seconds at most, and prints one line when it is newer than the installed program.
- The line names `safari-browser self-update` only when that command exists and accepts the installed program; otherwise it links to the manual steps.
- The comparison with the checkout stays as it is.

## Non-Goals

- Updating the program from the hook, also not as an option (recorded in #207).
- Asking more often, or a setting for the interval.

## Capabilities

### New Capabilities

- `safari-browser-release-check`: what the hook says about the latest release, and how often it asks.

### Modified Capabilities

(none)

## Impact

- Affected specs: safari-browser-release-check (new)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - plugins/safari-browser/skills/safari-browser/SKILL.md
    - tests/safari-browser/test_check_cli.py
