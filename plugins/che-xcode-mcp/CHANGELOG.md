# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [1.1.0] - 2026-12-26

### Changed

- Uses CheXcodeMCP 0.5.0. An idle server no longer uses the CPU (it used to look for input every 10 ms for each open session), and MCP 2026-07-28 is served next to the older versions. It needs macOS 15; on an older macOS the wrapper installs 0.3.0, the last version for it. See the [release notes](https://github.com/PsychQuant/che-xcode-mcp/releases/tag/v0.5.0).

## [1.0.3] - 2026-12-25

The binary is still 0.3.0.

### Fixed
- When the wrapper looks up the latest release, it takes the version only from an address on github.com. A network that sends the request to another host could name a version that does not exist (#209).

## [1.0.2] - 2026-12-24

### Fixed
- The wrapper checks the SHA-256 of a download, says why a download failed, and does not use the GitHub API, whose limit is shared by everyone behind one address. A new installation failed when that limit was reached. (#170)
- The wrapper names the release of the binary that it installs, 0.3.0. It asked for a release with the version number of the plugin, which does not exist, and took the latest one instead. After this update the binary is downloaded once more. (#176)
- A session that was open while the plugin was updated no longer puts the old binary back. This works for sessions that start with this version or a later one. (#181)
- The wrapper no longer installs a page that a network sends in place of the download, such as a login page. (#179)

## [1.0.1] - (date unknown — please fill in)

### Changed
- App Store Connect MCP Server — 103 tools across 16 domain managers covering the full ASC API + Xcode Organizer crash logs
