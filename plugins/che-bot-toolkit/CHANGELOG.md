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
- The hooks that you set up do not run in the session of the background check, and Claude Code keeps no record of that session on the disk, because it holds messages of the group. Only the hooks of an organization, in its managed settings or in a plugin that these turn on, still run (#238).
- That session does not read your auto memory or the state of git, and it writes no auto memory: a message of the group could ask for your notes, or end up in them (#238).
- The background check uses `curl` and `security` of macOS, also when the folder of `claude` holds programs with these names (#238).
- The skill tells the person who reviews to look for content in an item that is not from the group, such as that of the project or of a `CLAUDE.md`, and not to send it (#238).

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
- The background check stops before it reads messages when the pending file or the offset file cannot be written, for example because the folder does not exist, or the setting names a folder (#229) or a symbolic link that leads back to itself (#238). It also stops when `telegram_group_id` is not a number: with a name such as `@group` no message would match (#225).
- The background check stops before it reads messages also when the name of one of these files is too long, or the pending file or its folder is locked so that nobody can replace the file. The first added the same items again at every check (#242).
- Two projects in folders with the same name no longer keep each other from being checked, and no other account of the Mac can get in the way: what marks a running check is now in `~/Library/Application Support/bot-inbox/`, not in `/tmp`. A check that ended in any way no longer stops the later ones (#241).
- Two projects in folders with the same name each have their own background check. The one installed later took the place of the other. The name of the task now comes from the full path; run `inbox-install.sh … install` again, and the task that an older version installed for the project is replaced. Tasks of other projects stay; the script names one that has the old name of this project (#245).
- `inbox-install.sh` is right about tasks whose plist was edited by hand. A folder with a NUL in such a plist could make `uninstall` remove the task of another project; now nothing is done with it. The commands to remove a task also work when the label in the plist and the name of the file differ in letter case or Unicode form, or when the label was changed after launchd took the plist, and they leave a task that belongs to another plist. When the script could not read the plists to the end, `uninstall` still said that it was done; now it ends with an error (#256).
- `inbox-install.sh` shows control characters in a name as spaces. A line break in the name of a folder could add a line that looked like a command of the script (#256).
- The names of the project folder, of the log and of the folder of `claude` can hold a carriage return or another control character. With a carriage return, `inbox-install.sh` said that the task was installed, but the task used another name; run `install` again for such a project. With the others it stopped with an error of Python. A line break at the very end of the name of a folder still does not work (#269). The plist of the task is now in the binary format; `plutil -p <plist>` shows what is in it (#252).
- After the new `install`, other accounts of the Mac can no longer read the number of the group, the name of the repository, the members and the path of the project in the list of running programs during a background check (#245). The names of the log, the offset file and the pending file are still there, so do not put the path of the project into them.
- The reminder of items that wait for a review names the skill `inbox-pipeline`, which says how to review them (#242).
- Your own settings can no longer turn the content of files on again that a message names with `@`, in the session of the background check (#242).
- `inbox-install.sh` takes an absolute path of the log, the offset file or the pending file as it is. It put the folder of the project in front. It installs nothing when the log cannot be written or is a pipe, because then nobody could read why a check failed (#238).
- After an update of the plugin, run `inbox-install.sh … install` again: the task runs the script of the version that installed it. `status` now says when that is needed (#218).

## [0.1.0] - (date unknown — please fill in)

### Changed
- Telegram 群組訊息監控 → GitHub Issue 自動化 pipeline。支援多專案、多人消歧義、衝突解決、launchd 定時背景檢查。
