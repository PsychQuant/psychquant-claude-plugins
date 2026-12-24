## Problem

Four files under `plugins/` list `Write` or `Edit` without a path in `allowed-tools`. While Claude follows them, it can write any file without asking the user, files outside the project included.

## Root Cause

The review of #147 covers only the rules for Bash.

## Proposed Solution

- The four files no longer list these tools. None of their steps needs them: a script or an MCP tool writes the files, or a question to the user is right.
- `tests/repo/test_allowed_tools.py` fails for each rule of a tool that writes files and is not in a reviewed list. The list is empty.
- `docs/plugin-file-schemas.md` says how a rule with a path is written.

## Non-Goals

- `tools` of an agent, which limits the tools and approves nothing.

## Success Criteria

- The test names the five rules of the files before this change, and none after it.

## Impact

- Affected specs: skill-bash-preapproval (modified)
- Affected code:
  - Modified:
    - plugins/batch-ocr/commands/batch-ocr.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - plugins/batch-ocr/CHANGELOG.md
    - plugins/che-apple-dev/skills/apple-oauth-setup/SKILL.md
    - plugins/che-creative-suite/agents/creative-agent.md
    - plugins/che-creative-suite/CHANGELOG.md
    - docs/plugin-file-schemas.md
    - tests/repo/test_allowed_tools.py
