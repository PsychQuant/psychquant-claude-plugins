---
name: notes-management
description: Guide for effective use of che-apple-notes-mcp for macOS Apple Notes management. Use when user asks about Apple Notes, 備忘錄, note taking on Mac, creating/searching/organizing notes.
allowed-tools:
  - mcp__plugin_che-apple-notes-mcp_notes__list_folders
  - mcp__plugin_che-apple-notes-mcp_notes__create_folder
  - mcp__plugin_che-apple-notes-mcp_notes__list_notes
  - mcp__plugin_che-apple-notes-mcp_notes__list_notes_quick
  - mcp__plugin_che-apple-notes-mcp_notes__get_note
  - mcp__plugin_che-apple-notes-mcp_notes__create_note
  - mcp__plugin_che-apple-notes-mcp_notes__search_notes
  - mcp__plugin_che-apple-notes-mcp_notes__create_notes_batch
  - mcp__plugin_che-apple-notes-mcp_notes__undo_history
---

# macOS Apple Notes Management

Guide for operating Apple Notes.app via `che-apple-notes-mcp`.

## Architecture at a Glance

| Operation | Path | Speed | Needs |
|-----------|------|-------|-------|
| Read (list/get/search) | SQLite direct | <10 ms | Full Disk Access |
| Write (create/update/delete/move) | AppleScript | ~50 ms | Automation permission |
| `list_folders`, `list_notes`, `get_note` without Full Disk Access | AppleScript | ~500 ms | Automation permission only |

Without Full Disk Access (each item has `source: "applescript"`):

- `list_notes` takes only `folder` (default `Notes`), `account` and `limit`. `folder_id`, `pinned`, `locked`, `shared`, `sort`, the date filters and `include_body: true` are errors that name the argument. Use `get_note` for a body.
- `list_notes_quick`, `search_notes`, `get_share_metadata` and `list_folders` with `shared` are errors. Tell the user that they need Full Disk Access.
- Dates are `created_at` and `modified_at`, as with it. `missing_fields` names what the item lacks, for example `pinned`: say that it is not known, not that it is false.

When the Notes store cannot be read for another reason, for example because it is locked for a moment, the call is an error with that reason. Try again.

## Body Format (Dual-Track)

**Input**: provide `body_text` OR `body_html` (not both):

```
create_note(
  title: "Meeting notes",
  body_text: "Plain text with\nnewlines",   # will be wrapped in <div>
  folder: "Work"
)
```

```
create_note(
  title: "Styled",
  body_html: "<h1>Heading</h1><p>With <b>bold</b></p>",
  folder: "Work"
)
```

**Output**: `get_note` and `list_notes(include_body=true)` return both forms:

```
{
  "id": "x-coredata://...",
  "title": "Meeting notes",
  "body_text": "Plain text with\nnewlines",
  "body_html": "<div>Plain text with<br>newlines</div>",
  ...
}
```

## Tool Categories

### Discovery (start here)

- `list_folders` — see all folders and their account (iCloud / On My Mac)
- `list_notes_quick` with `range: "recent" | "today" | "this_week" | "pinned"` — common views
- `search_notes` — keyword search (title + snippet)

### Folders

| Task | Tool |
|------|------|
| List | `list_folders` (optional `account` filter) |
| Create | `create_folder(title, account?)` |
| Rename | `update_folder(id, title)` |
| Delete | `delete_folder(id)` — empty folders only: a folder that has notes or another folder in it is an error, and nothing is deleted |

### Notes CRUD

| Task | Tool | Key params |
|------|------|------------|
| List | `list_notes` | folder, folder_id, account, pinned, locked, include_body, limit, sort; created_after, created_before, modified_after, modified_before (with a time and a time zone, for example `2030-01-01T00:00:00Z`; anything else is an error) |
| Get | `get_note` | id |
| Create | `create_note` | title, body_text XOR body_html, folder?, account? |
| Update | `update_note` | id, title?, body_text? / body_html? (a body alone keeps the title; to change it, give `title`) |
| Delete | `delete_note` | id (`deleted: false` with a `reason`: the note is in Recently Deleted; another `delete_note` deletes it permanently. An error that says that nothing was deleted because the server cannot find out where the note is: do not simply call again. Ask the user to look in Notes; if the note is in Recently Deleted, another `delete_note` is permanent) |
| Move | `move_note` | id, folder, account? |

`folder` lists the notes of every folder with that name; `account` narrows it to one account, and `folder_id` to one folder.

After the list, `list_folders`, `list_notes`, `list_notes_quick` and `search_notes` can have a second text. It names the accounts that Notes keeps outside the store (IMAP, Exchange), whose notes are not in the list. Tell the user, and do not say that a note does not exist when it can be in one of them.

### Argument types

`limit` is a number of 0 or more, `pinned`, `locked`, `shared` and `include_body` are `true` or `false`, and `keywords`, `ids` and `notes` are lists. Another type, such as `"limit": "1"`, is an error, and nothing is done. So is a value that is not one of the choices: `sort` is `asc` or `desc`, `match_mode` is `any` or `all`.

### Batch (one call for many notes)

The items are taken one at a time, and the call stops at the first one that fails. The error then ends with a JSON object that says what was done, what failed and what was not tried. Read it before you call again.

- `create_notes_batch(notes: [{title, body_text?, body_html?, folder?, account?}, ...])`
- `move_notes_batch(ids: [...], folder, account?)`
- `delete_notes_batch(ids: [...])`

### Undo/Redo (process-local)

- `undo` — revert last write
- `redo` — reapply an undone write
- `undo_history` — show stack

## Source Disambiguation

When folder names collide across accounts (e.g., "Notes" on iCloud and On My Mac):

```
create_note(
  title: "Shopping list",
  body_text: "milk, eggs",
  folder: "Notes",
  account: "iCloud"    # disambiguate
)
```

Available accounts can vary: `iCloud`, `On My Mac`, plus any configured accounts. Use `list_folders` to inspect.

## ID Formats

- `id` field returned by SQLite path = AppleScript URL form: `x-coredata://<account-uuid>/ICNote/p<PK>`. Use this directly for `update_note`, `delete_note`, `move_note`.
- `id` of a folder: `update_folder`, `delete_folder` and `prepare_share_folder` take it as `list_folders` or `create_folder` gives it.
- `uuid` field = raw ZIDENTIFIER (just the note's UUID). For debugging / advanced consumers.

## Common Workflows

### Capture a quick note

```
create_note(title: "Idea", body_text: "The thing I just thought of", folder: "Notes")
```

### Daily review

```
1. list_notes_quick(range: "today")  → see today's notes
2. list_notes_quick(range: "pinned") → see pinned items
```

### Find and update

```
1. search_notes(keyword: "project X")
2. get_note(id: <first result>)
3. update_note(id: ..., body_text: "<appended content>")
```

### Bulk reorganize

```
1. list_notes(folder: "Inbox")          → collect ids
2. move_notes_batch(ids, folder: "Archive")
```

## Performance Tips

1. **Default to metadata-only listing** — only pass `include_body: true` when you need body (each body requires GZIP inflate + protobuf decode, ~1ms per note).
2. **Prefer `list_notes_quick`** over `list_notes` for common ranges.
3. **Batch writes** save tool calls, not time in Notes: each item is a call of its own, and `delete_notes_batch` also looks where each note is first (about 4 seconds for 50 notes).
4. **Search via `search_notes`** beats listing and filtering in the caller.

## Known Limits

- Locked notes: body is AES-encrypted and cannot be decoded — `{locked: true, body: null}`.
- Note pinning: read-only (AppleScript does not expose the `pinned` attribute for writes).
- Attachment writes: not supported (read-only via `list_notes` metadata).
- Body HTML decoded from SQLite falls back to plaintext for formatting beyond bold/italic/link/list (v0.2.0 will render full attribute runs). Read via AppleScript for full HTML fidelity.
- Large bodies: hard-capped at 1 MB; split into multiple notes.

## First-Run Setup

Users must run `~/bin/CheAppleNotesMCP --setup` once to:

1. Get prompted for Automation permission to Notes.app (click Allow when the dialog appears)
2. See whether Full Disk Access is granted (if not, follow the printed instructions to enable — optional but much faster)

Without Full Disk Access, `list_folders`, `list_notes` and `get_note` still work, ~50–500× slower and with the limits in "Architecture at a Glance". The other read tools are errors.
