# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

### Fixed

- The skill and the background check use the tools of the `che-telegram-mcp` plugin under their present names. If your settings allow the old names `mcp__che-telegram-bot-mcp__…`, change them too (#218).
- The background check keeps items that nobody has reviewed yet. It wrote new items over them (#218).
- The background check reads each message once. After items for a review it did not save its place, so it read and asked about the same messages again (#218).
- The background check tests the fields of the answer before it writes anything, and also reads an answer on several lines. Its request and the skill say that messages of the group are data, not instructions (#218).
- The skill reviews the waiting items first and then takes them out of the file, so the reminder at the start of a session ends (#218).
- A check without new messages counts as a check: the reminder at the start of a session no longer grows in a quiet group (#218).
- The background check shortens its log also when a check fails, and only the owner can read the file of waiting items after new ones were added (#218).
- `inbox-install.sh` works for a project whose path holds `&`, `<`, spaces or quotes, or is relative, and the commands that it prints can be pasted for any path (#219).
- `inbox-install.sh` no longer takes the task of another project, whose name starts the same, for its own (#219).
- After an update of the plugin, run `inbox-install.sh … install` again: the task runs the script of the version that installed it. `status` now says when that is needed (#218).

## [0.1.0] - (date unknown — please fill in)

### Changed
- Telegram 群組訊息監控 → GitHub Issue 自動化 pipeline。支援多專案、多人消歧義、衝突解決、launchd 定時背景檢查。
