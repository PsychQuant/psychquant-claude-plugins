# archive-first

Protect your files from AI-assisted deletion with the Archive-First strategy.

## What it does

This plugin protects files in `archive/` or `archived/` directories with PreToolUse hooks, and adds slash commands to make a backup and to switch the protection off and on:

| Part | Mechanism | How |
|------|-----------|-----|
| **PreToolUse hook (Bash)** | Blocks destructive commands | Denies any `rm`, `rmdir`, or `unlink` targeting `archive/` or `archived/` paths (regex `archived?/` — trailing slash required to avoid false positives on `git archive` or `tar archive.tar`) |
| **PreToolUse hooks (Write, Edit)** | Blocks overwriting archived files | Denies Write and Edit on any path containing `/archive/` or `/archived/` |
| **Slash commands** | Backup, and protection off/on | `/archive-first:archive-files`, `/archive-first:archived-unlock`, `/archive-first:archived-lock` |

The protection is the hooks. Nothing sets a filesystem flag on archived files, so tools outside Claude Code are not stopped.

> Both `archive/` (preferred for new directories — matches `git archive`, macOS Archive Utility, Gmail) and `archived/` (legacy, still common) receive identical protection. `/archive-first:archive-files` creates `archive/` only. See the [Archive-First Defense blog post](https://che-cheng.vercel.app/blog/vibe-coding-data-loss) Naming Note section for the design history.

## Commands

### `/archive-first:archive-files [path]`

Copy a directory to `archive/` with a timestamp, keeping modification times, and check the copy against the source by SHA-256.

```
/archive-first:archive-files ./src
# Creates: ./archive/src-20260310-143022
```

Without a path it archives the current directory, leaving out that directory's own `archive/` and `archived/` so a backup never contains earlier backups.

### `/archive-first:archived-unlock`

Switch the hooks off (creates `~/.cache/archive-first/disabled`), for example to clean up old backups. This applies to every `archive/` and `archived/` path, not to one directory.

### `/archive-first:archived-lock`

Switch the hooks back on (removes `~/.cache/archive-first/disabled`).

## How it works

**Before AI restructures your files:**
```bash
/archive-first:archive-files ./my-project
```

**During AI work:** the PreToolUse hooks block
1. any `rm`/`rmdir`/`unlink` command targeting `archive/` or `archived/` paths
2. any Write or Edit to a file under `archive/` or `archived/`

**If something goes wrong:**
```bash
mv ./my-project ./my-project.broken    # keep the damaged state aside first
cp -pR ./archive/my-project-20260310-143022 ./my-project
```

Move or rename `./my-project` before copying back: if it still exists, `cp -pR` puts the backup inside it (`./my-project/my-project-20260310-143022`) instead of replacing it.

Restoring only reads from the backup, so the hooks do not need to be switched off for it.

## Requirements

- `jq` on `PATH` — the hooks read the tool input with it
- `shasum` (ships with macOS) or `sha256sum` — `/archive-first:archive-files` verifies the copy with it

## Background

Read the full rationale: [Your AI Coding Agent Will Delete Your Files: The Archive-First Defense](https://che-cheng.vercel.app/blog/vibe-coding-data-loss)
