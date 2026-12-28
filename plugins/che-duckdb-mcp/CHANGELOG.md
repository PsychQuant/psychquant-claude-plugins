# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [2.5.0] - 2026-12-26

**Please update.** The server before this version could still lose tables on a connection opened with `read_only: true`.

### Changed

- The wrapper installs CheDuckDBMCP 2.5.0 ([release notes](https://github.com/PsychQuant/che-duckdb-mcp/releases/tag/v2.5.0)). `db_query` and `db_describe` only read, and `read_only: true` opens the file in DuckDB's read-only mode.
- What can stop working: with `read_only: true` the database file must already exist, and statements such as `ATTACH`, `SET` and `COPY … TO` run only in `db_execute`, which refuses everything on such a connection. Every query takes about 20 to 50 milliseconds longer.
- The skill says so, and names the known problems: there is no memory limit (PsychQuant/che-duckdb-mcp#7), values of some column types are missing from results (PsychQuant/che-duckdb-mcp#4), and JSON output changes some values (PsychQuant/che-duckdb-mcp#11).

## [2.4.0] - 2026-12-25

### Changed

- The skill lets Claude use nine tools without a question: those that read the documentation, `db_list_tables` and `db_info`. Claude Code now asks before the other five. It allowed every tool of the server, also `db_execute`, which can delete tables (#226). The five are `db_connect`, `db_query`, `db_describe`, `db_execute` and `refresh_docs`. This is in Manual mode; in auto mode a classifier decides.
- **Runs with `claude -p` can fail after this update.** Nobody can answer a question there, so Claude Code denies those five tools. Allow the ones that a run needs, for example with `--allowedTools "mcp__plugin_che-duckdb-mcp_duckdb__db_connect,mcp__plugin_che-duckdb-mcp_duckdb__db_query"`, or under `permissions.allow` in your settings.

### Fixed

- The wrapper names the release of the binary it installs, v2.3.0. It looked for a release with the version number of the plugin, which had none, installed the latest release in its place and recorded the wrong version (#190). The binary is still CheDuckDBMCP 2.3.0; where the wrong version was recorded, it is downloaded once more.
- The SessionStart hook offers an update also on a system without the `timeout` command (macOS 26 and before have none). It read no version there and said nothing (#187).
- Without the `timeout` command, the SessionStart hook also ends the child processes of a server that does not answer within 2 seconds, and does so when the program that started the hook ignores the alarm signal (#194).
- The SessionStart hook ends a server that does not answer the question for its version within 2 seconds also when the server or a child process of it ignores SIGTERM (#196).
- The wrapper and the SessionStart hook take the latest version only from an address on github.com. A network that sends the request to another host could name a version that does not exist (#209).

## [2.3.1] - 2026-12-24

### Fixed
- The update command that the session start shows replaces the binary with a new file, after a check of its SHA-256. It wrote into the old file, and macOS then ended servers that were started from it while an older one was still running. (#171)
- The wrapper checks the SHA-256 of a download, says why a download failed, and does not use the GitHub API, whose limit is shared by everyone behind one address. A new installation failed when that limit was reached. (#170)
- A session that was open while the plugin was updated no longer puts the old binary back. This works for sessions that start with this version or a later one. (#181)
- The wrapper no longer installs a page that a network sends in place of the download, such as a login page. (#179)
- The install command that the session start shows works with settings such as `fail-with-body` and `no-clobber` in `~/.curlrc`. (#175)
- The binary is still CheDuckDBMCP 2.3.0. The wrapper asks for a release 2.3.1 first, which does not exist, and then installs the latest one.

## [2.2.1] - (date unknown — please fill in)

### Changed
- Swift-native DuckDB MCP — dual-source docs (llms.txt + full docs) with TF-IDF search and fuzzy function matching, plus 6 local DB tools (14 total).
- Pinned duckdb-swift, surfaces real DuckDB error messages.
- SessionStart hook for version check
