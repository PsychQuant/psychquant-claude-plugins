---
description: Copy a directory to archive/ with a timestamp as a regression baseline
---

# Archive-First: Create Backup

Archive the specified directory (or current project) as a regression baseline before AI-assisted reorganization.

New backups go to `./archive/`. `archived/` is the older name: the hooks still protect it, but this command no longer creates it.

## Steps

1. Determine the target directory:
   - If `$ARGUMENTS` is provided, use it as the target path
   - If no arguments, use the current working directory

2. Create the archived copy with the bundled script. Pass the target as one quoted argument, or no argument for the current directory:
   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/scripts/archive-files.sh" "<target>"
   ```
   The script:
   - copies to `./archive/<dirname>-<YYYYMMDD-HHMMSS>` under the current directory
   - keeps each file's modification time (`cp -pR`)
   - leaves out the current directory's own `archive/` and `archived/` when the target is the current directory, so a backup never contains earlier backups or itself
   - compares the SHA-256 of every regular file in the source and in the copy

   Exit status: `0` copied and verified, `1` nothing copied (bad target), `2` the copy failed, `3` the copy differs from the source. On `2` or `3` the copy is left in place; report the script's message and do not delete it.

3. Confirm to the user, from the script's output:
   - Show the archived path (`archived:` line)
   - Show the number of files and that their SHA-256 matched (`files:` line)
   - If a `left out:` line was printed, say that the existing backup directories were not copied
   - Remind them that PreToolUse hooks will block destructive commands on `archive/` and `archived/`
