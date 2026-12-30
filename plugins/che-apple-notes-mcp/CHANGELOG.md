# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [0.7.0] - 2026-12-26

### Changed

- Uses CheAppleNotesMCP 0.7.0. An idle server no longer uses the CPU (it used to look for input every 10 ms for each open session), and MCP 2026-07-28 is served next to the older versions. It needs macOS 15; on an older macOS the wrapper installs 0.6.0, the last version for it. See the [release notes](https://github.com/PsychQuant/che-apple-notes-mcp/releases/tag/v0.7.0).

## [0.6.0] - 2026-12-24

### Changed

- Uses CheAppleNotesMCP 0.6.0. Several calls that reported success before are errors now: `delete_note` when the server cannot find out where the note is, `delete_folder` for a folder that has another folder in it, a number, a switch or a list that has the wrong type, a `limit` below 0, and filters of `list_notes` that do not work without Full Disk Access. Without Full Disk Access, the dates of a note are `created_at` and `modified_at` too. See the [release notes](https://github.com/PsychQuant/che-apple-notes-mcp/releases/tag/v0.6.0).
- The skill, the commands and the README describe this behavior. They said that every read works without Full Disk Access; only `list_folders`, `list_notes` and `get_note` do, and with fewer fields.

### Fixed

- The SessionStart hook offers an update also on a system without the `timeout` command (macOS 26 and before have none). It read no version there and said nothing (#187).
- Without the `timeout` command, the SessionStart hook also ends the child processes of a server that does not answer within 2 seconds, and does so when the program that started the hook ignores the alarm signal (#194).
- The wrapper names the release of the binary it installs, v0.6.0 in this version. It took the version of the plugin for it, so an update of the plugin alone would have recorded a version of the binary that does not exist (#195).
- The command that the SessionStart hook shows for a first installation installs the version that the wrapper wants and records it. It installed the latest release without a record, and the wrapper then downloaded the binary again (#193).
- The SessionStart hook ends a server that does not answer the question for its version within 2 seconds also when the server or a child process of it ignores SIGTERM (#196).
- The skill and the commands pre-approve the tools under the names that the server of this plugin has. No rule matched, so Claude Code asked for each tool. It still asks before a tool that changes, moves or deletes a note or folder, or takes a change back or makes it again (#217).

## [0.5.0] - 2026-12-24

### Changed
- Uses CheAppleNotesMCP 0.5.0. A list or an object for an argument that has to be text, and a date filter that cannot be read, are errors now. `delete_note` can answer `deleted: false` with a `reason`. See the [release notes](https://github.com/PsychQuant/che-apple-notes-mcp/releases/tag/v0.5.0).
- The skill says how the date filters of `list_notes` have to be written, and what `deleted: false` means.

### Fixed
- A session that was open while the plugin was updated no longer puts the old binary back. This works for sessions that start with this version or a later one. (#181)
- The wrapper no longer installs a page that a network sends in place of the download, such as a login page. (#179)
- The session start offers an update only when the release is newer. For some minutes after a release it could offer the older version. (#180)
- The install command that the session start shows works with settings such as `fail-with-body` and `no-clobber` in `~/.curlrc`. (#175)

## [0.4.0] - 2026-12-23

### Changed
- Uses CheAppleNotesMCP 0.4.0. `update_note` with a body alone keeps the title of the note; to change the title, give `title`. Other calls behave differently too: see the [release notes](https://github.com/PsychQuant/che-apple-notes-mcp/releases/tag/v0.4.0).
- The skill says that `update_note` with a body alone keeps the title.

### Fixed
- An update replaces the binary with a new file. Writing into the old one made macOS end servers that were started from it while an older one was still running. This holds for the wrapper and for the command that the session start shows. (#171)
- The wrapper checks the SHA-256 of a download, says why a download failed, and does not use the GitHub API, whose limit is shared by everyone behind one address. (#170)

## [0.3.0] - 2026-12-23

### Changed
- Uses CheAppleNotesMCP 0.3.0: fixes for `undo`, `redo` and the batch tools, and a binary that is signed with a Developer ID and notarized. See the [release notes](https://github.com/PsychQuant/che-apple-notes-mcp/releases/tag/v0.3.0).
- The skill says that the batch tools take their items one at a time.

## [0.2.1] - (date unknown — please fill in)

### Changed
- macOS Apple Notes MCP server — SQLite fast read + AppleScript write, 18 tools, FDA fallback
