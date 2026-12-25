# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [1.0.4] - 2026-12-25

### Fixed

- The SessionStart hook ends a server that is still running 2 seconds after it was asked for its version. The start of the session waited until such a server ended (#200).
- The skill and the commands pre-approve the tools under the names that the server of this plugin has. No rule matched, so Claude Code asked for each tool. It no longer asks before the tools that only read or search, nor before `zotero_create_item`, `zotero_add_item_by_doi`, `zotero_create_collection` and `import_publications_to_zotero`, which add new entries to your library. It still asks before a tool that changes, merges, removes or deletes something, adds an item to a collection, uploads or saves a file, builds the index or the graph, changes "My Publications", or changes the configuration (#217).
- The wrapper and the SessionStart hook take the latest version only from an address on github.com. A network that sends the request to another host could name a version that does not exist (#209).
- The binary is still 1.17.2.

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
