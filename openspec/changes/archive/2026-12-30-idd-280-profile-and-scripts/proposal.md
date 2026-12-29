## Why

The main skill of `safari-browser` did not name the preferred profile, the scripts with a name, the window that a command is for, or the cache that `pdf-cache` cannot read (#280).

## What Changes

- The main skill reads `safari-browser config` before its first command, and names the window of each command
- It says when a script is worth a name, and where to save it
- `config`, `script list` and `script show` are pre-approved; `script run` and `script save` are asked for
- It says that `pdf-cache` stops on the cache of a newer Safari

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `skill-bash-preapproval`: `script run` and `script save` are left out of the pre-approved subcommands

## Impact

- Affected specs: skill-bash-preapproval
- Affected code:
  - Modified: plugins/safari-browser/skills/safari-browser/SKILL.md, plugins/safari-browser/CHANGELOG.md, plugins/safari-browser/plugin.json, .claude-plugin/marketplace.json, tests/safari-browser/test_guidance.py, tests/repo/test_allowed_tools.py
  - New: (none)
  - Removed: (none)
