## Problem

- The session of `inbox-daemon.sh` reads what anybody in a Telegram group writes, and the settings of the user alone decide which tools it has. In the mode `bypassPermissions` it has all of them; in a mode that asks, nobody answers and every check fails.
- That session also names the last `update_id`. A wrong number makes Telegram drop messages that nobody read.
- The PATH in the plist lacks `~/.local/bin`, where the native installation puts `claude`, so the background check never finds it.
- A pending file in a folder that does not exist is noticed only after the session has answered. The log is readable for everybody, and holds text of the group.
- The skill `che-duckdb-mcp` pre-approves every tool of its server, also those that delete tables.
- Two specs say something else than the skill does.

## Root Cause

The background check gave one session two kinds of work: to get the messages, which needs tools, and to judge text of strangers, which must have none.

## Proposed Solution

- `inbox-daemon.sh` gets the messages from Telegram itself and passes them to a session without any tool. The number of the last message comes from Telegram.
- Without new messages, no session opens.
- `inbox-install.sh` writes the folder of the `claude` that it finds into the plist, or says that there is none.
- The script tests both files before it asks anybody, and keeps its log for the owner.
- The skill `che-duckdb-mcp` lists nine tools that only read.

## Non-Goals

- Questions in the group from the background. They need a tool that reaches other people, and nobody is there to agree. Open questions go into the item, for the person who reviews it.
- The statements that `db_query` runs. That is in the server: PsychQuant/che-duckdb-mcp#3.

## Success Criteria

- The new tests fail with the scripts before this change.
- Each flag of `claude` is in the official reference of the command line.

## Impact

- Affected specs: bot-inbox-background-check (modified), skill-files (modified)
- Affected code:
  - Modified:
    - plugins/che-bot-toolkit/scripts/inbox-daemon.sh
    - plugins/che-bot-toolkit/scripts/inbox-answer.py
    - plugins/che-bot-toolkit/scripts/inbox-install.sh
    - plugins/che-bot-toolkit/skills/inbox-pipeline/SKILL.md
    - plugins/che-bot-toolkit/CHANGELOG.md
    - plugins/che-duckdb-mcp/skills/che-duckdb-mcp/SKILL.md
    - plugins/che-duckdb-mcp/CHANGELOG.md
    - plugins/mcp-tcc/README.md
    - plugins/mcp-tcc/CLAUDE.md
    - plugins/mcp-tcc/CHANGELOG.md
    - plugins/mcp-tcc/skills/tcc-diagnose/SKILL.md
    - plugins/mcp-tcc/skills/tcc-instrument/SKILL.md
    - docs/plugin-file-schemas.md
    - tests/che-bot-toolkit/test_inbox_check.py
    - tests/repo/test_skills.py
