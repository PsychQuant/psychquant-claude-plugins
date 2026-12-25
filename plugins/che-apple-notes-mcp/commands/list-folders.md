---
name: list-folders
description: List all Apple Notes folders grouped by account
allowed-tools:
  - mcp__plugin_che-apple-notes-mcp_notes__list_folders
---

# List Folders

Call `list_folders` and present the result grouped by account (iCloud / On My Mac).

Show:
- Account name as heading
- Folder names as a list
- Note counts if easy to obtain (or skip — keep it fast)

Hide folders where `is_hidden` is true (system containers). Without Full Disk Access the folders do not have this field.

If a second text follows the list, it names accounts whose folders are not in it. Say so at the end.
