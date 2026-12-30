# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [2.0.1] - 2026-12-25

### Documentation
- README: the `/account-switch:list` sample output shows a `/Users/<you>/…` placeholder instead of a real home directory. (#148)

## [2.0.0] - 2026-12-25

### Changed
- The plugin is now called `account-switch`, because Claude Code reserves names that start with `claude-` for Anthropic (#152). A copy that is enabled for the user or in local scope changes to the new name by itself after the marketplace is updated; the new commands can take until the second new session. A copy in project scope has to be installed again under the new name, and a disabled copy keeps the old name until it is enabled. The commands are now `/account-switch:list`, `/account-switch:current`, `/account-switch:setup` and `/account-switch:switch`. The `claude-switch` shell function in `~/.zshrc` still works; its hint `/claude-switch:setup` is now `/account-switch:setup`.
- `setup` and `switch` no longer pre-approve `ln`, `cp` and `export`. Claude Code asks before it runs them. (#147)

## [1.0.0] - (date unknown — please fill in)

### Changed
- Claude Code 多帳號管理：switch（切換帳號）、list（列出帳號）、current（目前帳號）、setup（設定新帳號）
