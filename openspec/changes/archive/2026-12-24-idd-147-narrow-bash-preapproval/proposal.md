## Problem

Skills and commands of several plugins pre-approve every Bash command, or commands that can run any program or write any file (#147). While such a skill is active, Claude runs these commands without asking the user. Three commands of `batch-ocr` have the opposite fault: their rules match no command at all.

## Root Cause

- `allowed-tools` holds `Bash` or `Bash(*)`, or a rule for an interpreter, a package manager, or a tool with an option that writes a file or starts a program.
- `Bash(a:*, b:*)` is one rule, not two. It matches only a command that begins with the text `a:`.
- Nothing checks new rules, and the guide for new `safari-browser` playbooks asks for the rule that allows all of `safari-browser`.

## Proposed Solution

- Each skill and command pre-approves only a program of its plugin, or commands that cannot run any program of the caller's choice or write a file to any place. The user is asked before every other command.
- A test reads every Bash rule under `plugins/` and fails for a rule that is not in a reviewed list.

## Non-Goals

- The rules of `mcp-tcc`. Other changes to that plugin are open (#169).
- Rules for other tools, such as `Write`.
- The version numbers of the plugins.

## Success Criteria

- The new test passes, and fails with the files before this change.
- With the real CLI, each command that the skills write either runs without a prompt or asks for approval.

## Impact

- Affected specs: skill-bash-preapproval (new)
- Affected code:
  - New:
    - tests/repo/test_allowed_tools.py
  - Modified:
    - docs/plugin-file-schemas.md
    - plugins/batch-ocr/commands/batch-ocr.md
    - plugins/batch-ocr/commands/batch-ocr-resume.md
    - plugins/batch-ocr/commands/batch-ocr-status.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - plugins/che-apple-dev/skills/apple-agreement-accept/SKILL.md
    - plugins/che-apple-dev/skills/apple-oauth-setup/SKILL.md
    - plugins/che-apple-dev/skills/build-deploy/SKILL.md
    - plugins/che-apple-dev/skills/debug-crash/SKILL.md
    - plugins/che-apple-dev/skills/device-manage/SKILL.md
    - plugins/che-dropbox-ignore/commands/dropbox-ignore.md
    - plugins/claude-switch/commands/setup.md
    - plugins/claude-switch/commands/switch.md
    - plugins/gifthub/skills/gfh-import/SKILL.md
    - plugins/gifthub/skills/gfh-status/SKILL.md
    - plugins/safari-browser/skills/CONTRIBUTING-PLAYBOOKS.md
    - plugins/safari-browser/skills/safari-browser/SKILL.md
    - plugins/safari-browser/skills/safari-github-star/SKILL.md
    - plugins/safari-browser/skills/safari-google-fill/SKILL.md
    - plugins/safari-browser/skills/safari-plaud-upload/SKILL.md
    - plugins/tool-finder/skills/which/SKILL.md
    - plugins/tool-finder/skills/which-better/SKILL.md
  - Removed: (none)
