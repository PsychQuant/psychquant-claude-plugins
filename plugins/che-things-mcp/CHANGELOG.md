# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [2.0.0] - 2026-12-26

### Changed

- Uses CheThingsMCP 2.0.0. An idle server no longer uses the CPU (it used to look for input every 10 ms for each open session), and MCP 2026-07-28 is served next to the older versions. It needs macOS 15; on an older macOS the wrapper installs 1.8.0, the last version for it. See the [release notes](https://github.com/PsychQuant/che-things-mcp/releases/tag/v2.0.0).

## [1.8.0] - 2026-12-25

### Changed

- Uses CheThingsMCP 1.8.0. The auth token of Things 3 can stay in the macOS keychain, so it is kept across restarts and updates. `search_todos` and four other tools read in bulk: one search took about 6 seconds, with 1.7.1 about 82, each measured once on one Mac at a load average of 20 to 45. It takes longer when several calls come together, and much longer on a busy Mac (79 seconds in one case). A call no longer waits for Things 3 without an end: it fails after 120 seconds of waiting for its turn, or when Things 3 does not answer in time (about 120 seconds for one question, 300 for a whole request). In the second case the change may still have been made. Several calls that were accepted before are errors now: a date that could mean two days (`04/12/2027`, `next friday`), an argument of the wrong type, a tag name with a comma, and `set_auth_token` when there is a token already. `get_todos_in_area` no longer lists the projects of the area. See the [release notes](https://github.com/PsychQuant/che-things-mcp/releases/tag/v1.8.0).
- The README says how to store the token (#161). The skill and `/quick-task` say to give dates as `YYYY-MM-DD`.

### Fixed

- The wrapper names the release of the binary it installs, v1.8.0 in this version. It looked for a release with the version number of the plugin, which had none, installed the latest release in its place and recorded the wrong version (#190).
- The SessionStart hook offers an update also on a system without the `timeout` command (macOS 26 and before have none). It read no version there and said nothing (#187).
- Without the `timeout` command, the SessionStart hook also ends the child processes of a server that does not answer within 2 seconds, and does so when the program that started the hook ignores the alarm signal (#194).
- The SessionStart hook says that the server is registered with Claude Code only when `claude mcp add` succeeded. When it failed, the hook shows the reason and the command to register by hand (#186).
- On a first installation the SessionStart hook installs the version that the wrapper wants and records it. It installed the latest release without a record, and the wrapper then downloaded the binary again (#193).
- The SessionStart hook ends a server that does not answer the question for its version within 2 seconds also when the server or a child process of it ignores SIGTERM (#196).
- The `task-management` skill loads. Its file did not have the name `SKILL.md` (#217).
- The skill and the commands pre-approve the tools under the names that the server of this plugin has. No rule matched, so Claude Code asked for each tool. It still asks before a tool that changes, moves, completes, cancels or deletes something, empties the Trash or sets the auth token (#217).

## [1.7.2] - 2026-12-24

### Fixed
- The update command that the session start shows replaces the binary with a new file, after a check of its SHA-256. It wrote into the old file, and macOS then ended servers that were started from it while an older one was still running. (#171)
- The wrapper checks the SHA-256 of a download, says why a download failed, and does not use the GitHub API, whose limit is shared by everyone behind one address. A new installation failed when that limit was reached. (#170)
- A session that was open while the plugin was updated no longer puts the old binary back. This works for sessions that start with this version or a later one. (#181)
- The wrapper no longer installs a page that a network sends in place of the download, such as a login page. (#179)
- The session start offers an update only when the release is newer. For some minutes after a release it could offer the older version. (#180)
- The install command that the session start shows works with settings such as `fail-with-body` and `no-clobber` in `~/.curlrc`. (#175)
- The binary is still CheThingsMCP 1.7.1. The wrapper asks for a release 1.7.2 first, which does not exist, and then installs the latest one.

## [1.7.1] - 2026-10-19

### Changed
- Binary pin 1.7.1: AppleScript runs on the main thread, so `get_tags`, `get_areas` and `get_today` no longer stall for minutes; tags and areas are read in bulk. Tool calls now run one at a time on the server (a slow tool delays the others).

## [1.7.0] - 2026-10-18

### Changed
- Binary 1.7.0 is Developer ID signed and notarized, and reports a refused Apple Events call (`-1743`) with an actionable message; new `--setup` and `--print-tcc-path` flags.
- `hooks/check-mcp.sh`: the printed update command removes the old binary before downloading.
- README: the permission is Automation, not Accessibility.

## [1.6.2] - (date unknown — please fill in)

### Changed
- Things 3 任務管理 MCP Server - 47 個工具支援完整 GTD 工作流程
