# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [1.3.0] - 2026-12-26

### Changed

- Uses CheZoteroMCP 2.0.0. An idle server no longer uses the CPU (it used to look for input every 10 ms for each open session), and MCP 2026-07-28 is served next to the older versions. It runs on macOS 26 and later; on macOS 14 and 15 the wrapper installs 1.19.0. See the [release notes](https://github.com/PsychQuant/che-zotero-mcp/releases/tag/v2.0.0).

## [1.2.0] - 2026-12-26

The binary is now [1.19.0](https://github.com/PsychQuant/che-zotero-mcp/releases/tag/v1.19.0). Please update: when two tools that read the library are called at the same time, 1.17.2 and 1.18.0 often end the whole server.

### Changed

- The wrapper installs version 1.19.0 of the binary (#272).
  - Calls at the same time no longer end the server when they read the library (PsychQuant/che-zotero-mcp#38).
  - Semantic search works on a new installation (PsychQuant/che-zotero-mcp#35), and after a restart without building the index again (PsychQuant/che-zotero-mcp#18). Run `zotero_build_index` once after this update; the first run downloads the model (1.2 GB).
  - Without `mlx.metallib`, the tools of semantic search return an error. They do not end the server any more.
- The skill says how long the first index takes, and when to build it again (#272).

### Known issues

- The graph tools, `graph_import_from_zotero` included, can still end the server when several of them are called at the same time (PsychQuant/che-zotero-mcp#39).
- Version 1.19.0 of the binary was not run on macOS 14 or 15.

## [1.1.0] - 2026-12-26

The binary is now [1.18.0](https://github.com/PsychQuant/che-zotero-mcp/releases/tag/v1.18.0). Update before you merge duplicates: 1.17.2 deletes their attachments and notes for good.

### Added

- The wrapper installs `mlx.metallib`, the GPU code for semantic search, when `~/bin` has none, after a check of its SHA-256. It never replaces a file that is there, because other programs use the same name. Without that file, `zotero_build_index` ended the whole server (#266).

### Changed

- The wrapper installs version 1.18.0 of the binary (#266). A merge of duplicates moves their attachments and notes to the item that you keep, and stops with a list before it loses something or makes something public. What else changed is in the release notes.

### Known issues

- On a new installation, semantic search does not work yet, because the default model has no weights in the format that the server loads (PsychQuant/che-zotero-mcp#35).
- Version 1.18.0 of the binary was not run on macOS 14 or 15.

## [1.0.4] - 2026-12-25

The binary is still 1.17.2.

### Fixed

- The SessionStart hook ends a server that is still running 2 seconds after it was asked for its version. The start of the session waited until such a server ended (#200).
- The skill and the commands pre-approve the tools under the names that the server of this plugin has. No rule matched, so Claude Code asked for each tool. It no longer asks before the tools that only read or search, nor before `zotero_create_item`, `zotero_add_item_by_doi`, `zotero_create_collection` and `import_publications_to_zotero`, which add new entries to your library. It still asks before a tool that changes, merges, removes or deletes something, adds an item to a collection, uploads or saves a file, builds the index or the graph, changes "My Publications", or changes the configuration (#217).
- The wrapper and the SessionStart hook take the latest version only from an address on github.com. A network that sends the request to another host could name a version that does not exist (#209).

## [1.0.3] - 2026-12-24

### Fixed
- The update command that the session start shows replaces the binary with a new file, after a check of its SHA-256. It wrote into the old file, and macOS then ended servers that were started from it while an older one was still running. (#171)
- The wrapper checks the SHA-256 of a download, says why a download failed, and does not use the GitHub API, whose limit is shared by everyone behind one address. A new installation failed when that limit was reached. (#170)
- The wrapper names the release of the binary that it installs, 1.17.2. It asked for a release with the version number of the plugin, which does not exist, and took the latest one instead. After this update the binary is downloaded once more. (#176)
- A session that was open while the plugin was updated no longer puts the old binary back. This works for sessions that start with this version or a later one. (#181)
- The wrapper no longer installs a page that a network sends in place of the download, such as a login page. (#179)
- The session start offers an update only when the release is newer. For some minutes after a release it could offer the older version. (#180)
- The install command that the session start shows works with settings such as `fail-with-body` and `no-clobber` in `~/.curlrc`. (#175)

## [1.0.2] - (date unknown — please fill in)

### Changed
- Zotero reference manager + academic search + knowledge graph MCP Server
