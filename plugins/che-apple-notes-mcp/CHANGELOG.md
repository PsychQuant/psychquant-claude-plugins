# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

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
