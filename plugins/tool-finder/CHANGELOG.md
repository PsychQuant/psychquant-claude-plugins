# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [1.1.0] - 2026-12-25

### Changed
- `which` and `which-better` no longer pre-approve `claude`, `Rscript`, package managers, `command`, `sed` and `sort`. Both skills start a `claude -p` of their own, so Claude Code now asks in every run. (#147) This is in Manual mode; in auto mode a classifier decides.
- **The two skills do not work inside `claude -p` after this update**, unless you allow their commands there. Nobody can answer a question in such a run, so Claude Code denies the commands. Allow them with `--allowedTools`, or under `permissions.allow` in your settings.

## [1.0.0] - (date unknown — please fill in)

### Changed
- 找出任務可用的工具（MCP、Skills、CLI）或搜尋更好的替代方案
