## Problem

The SessionStart hook of `che-bot-toolkit` never runs, because no `hooks.json` names it (#213). When it runs, it puts the file names from the settings of the project into the code of a Python program (#215): a name with an apostrophe hides the items that wait for a review, and a crafted name runs as code. Python also loads modules from the project, so a `json.py` there runs too.

## Root Cause

- `python3 -c "…'$NAME'…"` makes a name a part of the program, and `python3 -c` looks for modules in the current directory first. The two scripts of the plugin do the same. The background script also puts the name of the project into AppleScript, and calculates with the text of the offset file, where bash runs a `$(…)`.
- The plugin has no `hooks/hooks.json`. The file of its skill is not called `SKILL.md`, so Claude Code does not load the skill that the hook names.

## Proposed Solution

- Names, settings and texts go to `python3 -I` and `osascript` as arguments. The background script takes only a whole number from the offset file.
- `hooks/hooks.json` registers the hook. The background script marks the session that it opens, and the hook stays silent there: that session must answer with JSON only.
- The skill file is called `SKILL.md`. Its text stays the same.

## Non-Goals

- The names of the MCP tools in the skill and in the background script.
- The property list that `inbox-install.sh` writes.
- The version number of the plugin.

## Success Criteria

- The new tests pass, and fail with the files before this change.
- `claude --plugin-dir` runs the hook in a project with the settings file and lists the skill.

## Impact

- Affected specs: bot-inbox-session-check (modified)
- Affected code:
  - New:
    - plugins/che-bot-toolkit/hooks/hooks.json
    - plugins/che-bot-toolkit/skills/inbox-pipeline/SKILL.md
  - Modified:
    - plugins/che-bot-toolkit/hooks/inbox-check.sh
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - tests/che-bot-toolkit/test_inbox_check.py
  - Removed:
    - plugins/che-bot-toolkit/skills/inbox-pipeline/inbox-pipeline.md
