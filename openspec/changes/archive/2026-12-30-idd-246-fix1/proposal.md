## Problem

The review of the pull request for issue 246 found places where the hook says nothing, or where a text says more than the hook does.

- `tab focus --foreground` brings Safari to the front without a question, from the Bash tool and from `safari-browser mcp`. There it is the only `tab` tool with that flag, because the server hides the command behind `tab <N>` and `tab new`.
- The changelog and the main skill read as if a command without a flag could not bring Safari to the front. Version 2.9.0 of the program does that for `open`, for `tab new`, and for `upload` without `--js` when Accessibility is granted.
- The time of the hook grows with the square of the length of the command: 30 KB of short commands took almost 7 seconds, and twice as long on a busy machine. Its limit is 10 seconds.
- A program that the command looks up with `$(command -v safari-browser)` is not recognised.

## Root Cause

- PsychQuant/safari-browser#494 gave `tab focus` the flag three days before the hook was written, and the hook still took it for a command without one. It left a call of `tab` out when one of its words was `focus`, `is-marked` or `unmark`, also when that word was the value of an option.
- In the pattern for `<<` and `<<<` the `\G` stood in each branch of the alternation. Perl then does not tie the pattern to the place, and looks through the rest of the text at each word.

## Proposed Solution

- `tab focus` counts like the other forms of `tab`, in the hook and in the matcher for the tools of the server. `is-marked` and `unmark` count only as the first word after `tab`.
- One `\G` stands in front of the whole pattern.
- `command -v`, `type`, `whence` and `which` with the name of the program say that a variable or a substitution can be the program.
- The main skill says that the hook asks about three flags only, and what an older version does without one. Its examples of `upload` name `--js` or `--native`.

## Non-Goals

- A question for a command without a flag. Issue 246 has a closed list of flags, and PsychQuant/safari-browser#494 changes the program itself.
- Other shell forms and launchers (`function f { ...; }`, a here-string, `parallel`), and a flag that comes from `$(echo --native)`, `printf -v` or `read`.

## Success Criteria

- The new tests pass, and fail with the hook and the texts before this change.

## Impact

- Affected specs: safari-browser-ask-before-front (modified)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/ask-before-front.pl
    - plugins/safari-browser/hooks/hooks.json
    - plugins/safari-browser/skills/safari-browser/SKILL.md
    - plugins/safari-browser/CHANGELOG.md
    - plugins/safari-browser/plugin.json
    - .claude-plugin/marketplace.json
    - tests/safari-browser/test_ask_before_front.py
    - tests/safari-browser/test_guidance.py
