## Problem

The CLI `safari-browser` goes from 2.9.0 to 3.0.0, and the plugin still describes 2.9.0 in many places.

- The skills say that a new tab becomes the current one, that four commands act by the position of a window, and that `pdf-cache` stops on the cache of a recent Safari. Examples without a target stop at their second step.
- `dialog save-pdf` is new and writes a file. The rule `dialog *` of the main skill runs it without a question.
- The question before `--native` and `--allow-hid` says that the keyboard is used. Version 3.0.0 presses no key.
- The session start tells about a newer release, and not that its first number means changes for scripts.

## Root Cause

The texts were written against a build between the two versions, or against 2.9.0, and do not say which.

## Proposed Solution

- The skills are written for 3.0.0, and mark what differs in 2.9.0.
- The main skill pre-approves `dialog list` and `dialog dismiss`, and not `dialog save-pdf`.
- The question says what holds in both versions: Safari comes to the front, and the person should not type or copy until it is done.
- The session start prints a second line with the address of the changelog when the first number differs.

## Non-Goals

- A check of the installed version in the skills. The differences are marked where they matter.
- A question for a command that changes the tab which a window shows (`tab focus`). The skill tells the agent to ask.

## Success Criteria

- The new tests pass, and fail with the hooks and the texts before this change.

## Impact

- Affected specs: safari-browser-release-check, skill-bash-preapproval, safari-browser-ask-before-front (modified)
- Affected code:
  - Modified:
    - plugins/safari-browser/hooks/check-cli.sh
    - plugins/safari-browser/hooks/ask-before-front.pl
    - plugins/safari-browser/skills/safari-browser/SKILL.md
    - plugins/safari-browser/skills/safari-browser/references/command-results.md
    - plugins/safari-browser/skills/forms-fill/SKILL.md
    - plugins/safari-browser/skills/safari-github-star/SKILL.md
    - plugins/safari-browser/skills/safari-plaud-upload/SKILL.md
    - plugins/safari-browser/skills/CONTRIBUTING-PLAYBOOKS.md
    - plugins/safari-browser/CLAUDE.md
    - plugins/safari-browser/CHANGELOG.md
    - plugins/safari-browser/plugin.json
    - .claude-plugin/marketplace.json
    - tests/safari-browser/test_check_cli.py
    - tests/safari-browser/test_ask_before_front.py
    - tests/safari-browser/test_guidance.py
    - tests/repo/test_allowed_tools.py
