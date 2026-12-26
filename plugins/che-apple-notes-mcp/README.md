# che-apple-notes-mcp

macOS Apple Notes MCP plugin. Wraps [CheAppleNotesMCP](https://github.com/PsychQuant/che-apple-notes-mcp) — a native Swift binary that reads via SQLite (fast path) and writes via AppleScript (CloudKit-safe).

## Features

- **21 MCP tools** covering folders, notes CRUD, search, batch ops, undo/redo, and **CloudKit sharing visibility**
- **SQLite fast read**: `list_notes` over 1000+ notes in <10 ms vs ~5 s with AppleScript
- **AppleScript safe write**: CloudKit sync untouched
- **Dual-track body**: accept plaintext or HTML on input; return both on read
- **Shared note/folder awareness**: every read emits `shared: Bool`; filter collections via `shared: true|false`
- **Share metadata + workflow helpers** (v0.2.0): read `ZICINVITATION` without deserializing the CKShare BLOB, and trigger Notes.app's native Share sheet for manual invitation
- **Account disambiguation**: handle iCloud + On My Mac + other accounts
- **Works in part without Full Disk Access**: `list_folders`, `list_notes` and `get_note` ask Notes with AppleScript then; see [Permissions](#permissions)

## Installation

Via marketplace:

```
claude plugin marketplace add kiki830621/psychquant-claude-plugins
claude plugin install che-apple-notes-mcp@psychquant-claude-plugins
```

The wrapper downloads the `CheAppleNotesMCP` binary from GitHub Releases on first use.

## First-Run Setup

```bash
~/bin/CheAppleNotesMCP --setup
```

This:
1. Probes Full Disk Access. If denied, prints instructions.
2. Dispatches a trivial AppleScript to trigger the Automation permission dialog for Notes.app.

**Optional but strongly recommended**: grant Full Disk Access to enable the SQLite fast path. Without it, only `list_folders`, `list_notes` and `get_note` can read, 50–500× slower and with fewer fields.

## Permissions

| Permission | Why | How |
|------------|-----|-----|
| Automation → Notes.app | All write tools + workflow helpers | Prompt appears on first write |
| Full Disk Access (recommended) | SQLite fast reads + `shared` filter + `get_share_metadata` | System Settings → Privacy & Security → Full Disk Access, add `~/bin/CheAppleNotesMCP` |

Without Full Disk Access:

- `list_notes` takes `folder` (default `Notes`), `account` and `limit`. Every other filter, `sort` and `include_body: true` are errors that name the argument.
- `list_notes_quick`, `search_notes`, `get_share_metadata` and the `shared` filter are errors.
- Dates are `created_at` and `modified_at`, as with it. `missing_fields` names the fields that only the store of Notes has.

With Full Disk Access, the lists do not have the accounts that Notes keeps outside its store, for example IMAP and Exchange. A second text after the list names them.

## Tools (21)

An argument of the wrong type, for example `"limit": "1"`, a `limit` below 0, and a value that is not one of the choices are errors, and nothing is done.

### Folders (4)
- `list_folders` (supports `shared: bool?` filter)
- `create_folder`, `update_folder`, `delete_folder` (`update_folder` and `delete_folder` take the `id` that `list_folders` gives; a folder that has notes or another folder in it is not deleted)

### Notes CRUD (7)
- `list_notes` (supports `shared: bool?` filter), `list_notes_quick`, `get_note`
- `create_note`, `update_note`, `delete_note`, `move_note`
- `delete_note` moves a note to Recently Deleted. It deletes a note permanently that is already there, and deletes nothing, with an error, when the server cannot find out where the note is

### Search (1)
- `search_notes` (supports `shared: bool?` filter)

### Batch (3)
- `create_notes_batch`, `move_notes_batch`, `delete_notes_batch`

### Sharing (3, new in v0.2.0)
- `get_share_metadata` — read `ZICINVITATION` (shareURL, invitation counts, receivedDate, serverShareDataPresent) without touching the CKShare BLOB
- `prepare_share_note` — activate Notes.app, focus a note, open `File → Share Note…` (user completes invitation manually)
- `prepare_share_folder` — same flow for folders (`Share Folder…`)

### Undo/Redo (3, process-local)
- `undo`, `redo`, `undo_history`

> All read tools now emit `shared: Bool` on every folder/note (derived from AppleScript `shared` property + SQLite heuristic on `ZSERVERSHAREDATA` / `ZZONEOWNERNAME`).

## Slash Commands

- `/new-note` — quickly create a note
- `/search-notes` — search and show results
- `/list-folders` — view folder hierarchy

## Skill

`notes-management` auto-loads when the conversation mentions Apple Notes, 備忘錄, or note-taking on Mac.

## Known Limits

- Locked notes: body is AES-encrypted and cannot be read.
- Pinning: read-only (AppleScript doesn't expose `pinned` for writes).
- Attachments: read-only metadata (no upload/replace).
- Body HTML from SQLite: falls back to plaintext for formatting beyond common inline styles. AppleScript path returns full HTML fidelity.
- Large bodies: 1 MB cap per note.
- **CloudKit share creation / invitation / revocation**: explicitly NOT implemented — Notes.app's CKContainer is private; no public API path exists. The `prepare_share_*` workflow helpers are the intended escape valve (Path D per `openspec/specs/apple-notes-sharing-workflow/`).

## Version History

See [CHANGELOG.md](https://github.com/PsychQuant/che-apple-notes-mcp/blob/main/CHANGELOG.md) on the upstream repo.

- **v0.7.0** (2026-12-26) — macOS 15 is required; on an older macOS the plugin installs v0.6.0. An idle server no longer uses the CPU, and MCP 2026-07-28 is served next to the older versions.
- **v0.6.0** (2026-12-24) — `delete_note` deletes nothing when the server cannot find out where the note is, and `delete_folder` refuses a folder that has another folder in it. Arguments of the wrong type and a `limit` below 0 are errors. Without Full Disk Access, `list_notes` refuses the filters that it cannot use, and the dates are `created_at` and `modified_at`. The folder tools take the id that `list_folders` gives, and the lists name the accounts that they do not have
- **v0.5.0** (2026-12-24) — A list or an object for an argument that has to be text, and a date filter that cannot be read, are errors. `delete_note` leaves a note that has just gone to Recently Deleted there and answers `deleted: false`; `undo` no longer makes a note twice when the history has two deletes of it. A session that was open during an update no longer puts the old binary back
- **v0.4.0** (2026-12-23) — `update_note` with a body alone keeps the title; to change it, give `title`. `list_folders`, and `list_notes` with `folder`, work on macOS 27.4; a folder that does not exist and a failed read are errors. `undo` and `redo` stop at a change whose outcome is not known. The plugin installs an update as a new file and checks its SHA-256
- **v0.3.0** (2026-12-23) — `undo` and `redo` restore notes and no longer delete one permanently that is in Recently Deleted; the batch tools take their items one at a time and say what they did when they stop. The binary is signed with a Developer ID and notarized, so macOS can ask for the permissions again
- **v0.2.1** (2026-04-22) — Plugin wrapper now version-aware (re-downloads `~/bin/CheAppleNotesMCP` when binary lags upstream release)
- **v0.2.0** (2026-04-22) — 6 new tools for Apple Notes sharing, `shared: Bool` on all reads, 112 unit + 11 E2E tests
- **v0.1.0** (2026-04-21) — initial release, 18 tools, dual-track architecture

## License

MIT © Che Cheng
