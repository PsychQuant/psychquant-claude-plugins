# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

### Changed

- The background check gets the messages from Telegram itself, with the bot token that `che-telegram-mcp` keeps in the Keychain, and opens a session of Claude only when there are new ones. That session can use no tool at all, whatever your settings allow, so no text of the group can make it do something. It no longer asks questions in the group and does not look at GitHub: open questions are at the end of an item, for the person who reviews it. You no longer need to allow `get_updates` and `send_message` for it (#225).
- Only the owner can read the log of the background check, because it can hold text of the group (#229).

### Fixed

- The skill uses the tools of the `che-telegram-mcp` plugin under their present names. If your settings allow the old names `mcp__che-telegram-bot-mcp__…`, change them too (#218).
- The background check keeps items that nobody has reviewed yet. It wrote new items over them (#218).
- The background check reads each message once. After items for a review it did not save its place, so it read and asked about the same messages again (#218).
- The background check tests the fields of the answer before it writes anything, and also reads an answer on several lines. Its request and the skill say that messages of the group are data, not instructions (#218).
- The skill reviews the waiting items first and then takes them out of the file, so the reminder at the start of a session ends (#218).
- A check without new messages counts as a check: the reminder at the start of a session no longer grows in a quiet group (#218).
- The background check shortens its log also when a check fails, and only the owner can read the file of waiting items after new ones were added (#218).
- `inbox-install.sh` works for a project whose path holds `&`, `<`, spaces or quotes, or is relative, and the commands that it prints can be pasted for any path (#219).
- `inbox-install.sh` no longer takes the task of another project, whose name starts the same, for its own (#219).
- `inbox-install.sh` puts the folder of the `claude` that it finds into the task, so the background check also works with the native installation in `~/.local/bin`. When it finds none, it says so and installs nothing (#227).
- The number of the last message comes from Telegram. A session that named a wrong one could make Telegram drop messages that nobody had read (#225).
- The background check stops before it reads messages when the pending file or the offset file cannot be written, for example because the folder does not exist or the setting names a folder (#229). It also stops when `telegram_group_id` is not a number: with a name such as `@group` no message would match (#225).
- After an update of the plugin, run `inbox-install.sh … install` again: the task runs the script of the version that installed it. `status` now says when that is needed (#218).

## [0.1.0] - (date unknown — please fill in)

### Changed
- Telegram 群組訊息監控 → GitHub Issue 自動化 pipeline。支援多專案、多人消歧義、衝突解決、launchd 定時背景檢查。
