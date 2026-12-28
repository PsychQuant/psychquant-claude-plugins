## Problem

- The SessionStart hook of `che-dropbox-ignore` marks every folder with a known name below the current folder each time Claude Code starts, and prints only how many. `/dropbox-ignore` does the same. The help page of Dropbox says that a marked file is deleted from its server and from the other devices.
- `.git`, `.xcodeproj`, `dist` and others can hold the only copy of something.
- The program sets `com.dropbox.ignored` in every place. For Dropbox on File Provider the help page names another attribute.

## Root Cause

The program knows one action: scan and mark at once. The hook and the command share it.

## Proposed Solution

- No hook. The program lists with `preview`, and marks with `mark` only the paths in its arguments.
- The preview has the full paths in groups, what a mark does, and how to undo it. Paths that may be the only copy are apart, and `mark` takes them only with a flag.
- `/dropbox-ignore` shows the preview and asks. Only `preview` is pre-approved.
- The attribute follows the help page.
- The changelog and the command say how to find and remove marks of older versions.

## Non-Goals

- A test in a real Dropbox folder. What Dropbox does with a mark is known only from its help page.
- Removing the marks that older versions set. The user does that, path by path.
- Other names of the Dropbox folder, such as `Dropbox-Personal`. The program does not look there, as before.
- The ignore rules of Dropbox (`rules.dropboxignore`), which are for files that do not exist yet.

## Success Criteria

- Tests with a temporary home folder run the program of the repository and read the attributes.

## Impact

- Affected specs: dropbox-ignore (new), skill-bash-preapproval (modified)
- Affected code:
  - New:
    - plugins/che-dropbox-ignore/build.sh
    - tests/che-dropbox-ignore/test_dropbox_ignore.py
  - Modified:
    - plugins/che-dropbox-ignore/Sources/main.swift
    - plugins/che-dropbox-ignore/bin/dropbox-ignore
    - plugins/che-dropbox-ignore/commands/dropbox-ignore.md
    - plugins/che-dropbox-ignore/.claude-plugin/plugin.json
    - plugins/che-dropbox-ignore/CHANGELOG.md
    - tests/repo/test_allowed_tools.py
    - .github/workflows/tests-macos.yml
    - .claude-plugin/marketplace.json
    - MARKETPLACES.md
    - README.md
    - CLAUDE.md
  - Removed:
    - plugins/che-dropbox-ignore/hooks/hooks.json
