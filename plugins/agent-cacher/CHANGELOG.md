# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [0.1.1] - 2026-12-25

### Changed

- The wrapper downloads to a new file, checks that it is a program and that its SHA-256 is the published one, and only then replaces the installed binary. When the published SHA-256 cannot be read, it installs the program and says that it was not compared. The server also starts when only `cacher` could not be downloaded (#183).
- The server starts without waiting for `cacher`, which the wrapper now installs or updates in the background, one session at a time. After a first installation or an update, `cacher` can be there a little later than the server (#188).

### Fixed

- A failed update starts the installed server and shows the reason. It ended without a server before (#183).
- A session that started before an update of the plugin no longer replaces a newer binary with an older one (#183).
- The programs are still `cacher` and `cacher-mcp` 0.1.0.

## [0.1.0] - (date unknown — please fill in)

### Changed
- Explicit-lookup cache for AI agent shell calls — records every invocation to SQLite, exposes cache.{lookup,fetch,recent,diff} via MCP so the agent decides when to reuse cached output instead of re-running
