## Why

An agent can add `--native` or `--allow-hid` to a command of safari-browser on its own. Safari then comes to the front and takes the keyboard while the person is typing in another app. The maintainer asked for a hook that does not forbid this, and asks first (#246).

## What Changes

- A PreToolUse hook of the plugin `safari-browser` answers `ask` for a call with `--foreground`, `--native` or `--allow-hid`.
- It covers the Bash tool and the tools of `safari-browser mcp`.
- The skill says to look for a way without these flags first, and `safari-plaud-upload` takes such a way first.

## Measured before (Claude Code 2.1.358, 2026-12-28)

- In `bypassPermissions` mode the answer `ask` is kept: a terminal shows the question with the reason, and a run with `-p` does not run the command and gives the agent the reason.
- With the condition `Bash(safari-browser *)` or `Bash(*/safari-browser *)` the hook was not called for `timeout 60 safari-browser ...`, `find ... -exec safari-browser ...`, `bash -c '...'` and `bash <<EOF`. So it has no condition. It takes about 10 ms for a command without a flag.
- One exception was seen: a command that also writes to a protected path (`~/.claude/...`) ran in that mode without a question.

## Non-Goals

- A boundary against an agent that hides the flag, for example in a script or a variable.
- The program itself: its own flags and texts are in PsychQuant/safari-browser#494.

## Impact

- Affected specs: safari-browser-ask-before-front (new)
- Affected code:
  - New: plugins/safari-browser/hooks/ask-before-front.pl, tests/safari-browser/test_ask_before_front.py
  - Modified: plugins/safari-browser/hooks/hooks.json, plugins/safari-browser/skills/safari-browser/SKILL.md, plugins/safari-browser/skills/safari-plaud-upload/SKILL.md, plugins/safari-browser/CHANGELOG.md, plugins/safari-browser/plugin.json, .claude-plugin/marketplace.json
