# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [3.0.0] - 2026-12-26

### If you used an earlier version

Earlier versions marked paths in your Dropbox folder without a list. According to the [help page of Dropbox](https://help.dropbox.com/sync/ignored-files), Dropbox deletes a marked path from dropbox.com and from your other devices, and the copy on this Mac stays. This update does not remove those marks. Please look at what was marked, above all `.git`, `.xcodeproj`, `dist` and `target`.

**What can be marked.** Every path with one of these names below the folder where it ran: `.git`, `.build`, `.swiftpm`, `node_modules`, `.next`, `.nuxt`, `dist`, `.cache`, `__pycache__`, `.venv`, `venv`, `.tox`, `target`, `Pods`, `.gradle`, `.dart_tool`, `.pub-cache`, `xcuserdata`, folders that end with `.xcodeproj`, `.xcworkspace` or `.dSYM`, files that end with `.profraw` or `.profdata`, and `build` beside a `package.json` or `CMakeLists.txt`.

**When.** Each time you ran `/dropbox-ignore`. If you installed the plugin new since 2026-03-14, also at each start of Claude Code in a folder of Dropbox. Both show the version 2.1.0.

**How to find the marks.** This only reads, and can take minutes. A message that one of the two folders does not exist is normal:

```bash
/usr/bin/find -H ~/Dropbox ~/Library/CloudStorage/Dropbox -xattrname com.dropbox.ignored
```

**How to undo a mark.** Dropbox then syncs the copy on this Mac again. The first command is for marks of earlier versions, the second for marks that 3.0.0 sets below `~/Library/CloudStorage`:

```bash
/usr/bin/xattr -d com.dropbox.ignored '<path>'
/usr/bin/xattr -d 'com.apple.fileprovider.ignore#P' '<path>'
```

### Removed
- The hook at the start of Claude Code. The plugin does nothing on its own now. (#264)

### Changed
- `/dropbox-ignore` first lists the full paths, what a mark does, and how to undo it. It marks only the paths that you agree to. (#264)
- Paths that might be the only copy are listed apart and are not proposed: `.git`, `.swiftpm`, `dist`, `target`, `Pods`, `venv`, `xcuserdata`, `.xcodeproj`, `.xcworkspace`, `.dSYM` and `build`. (#264)
- The program `dropbox-ignore` has the subcommands `preview`, which only reads, and `mark`. With a path alone, which marked everything before, it now changes nothing and shows how to use it. (#264)
- `/dropbox-ignore` pre-approves only the preview, no longer every Bash command. (#147) (#264)
- The program also runs on Macs with Intel, and from macOS 13. (#264)

### Fixed
- Below `~/Library/CloudStorage`, where Dropbox runs on File Provider, the mark is the one that the help page names, `com.apple.fileprovider.ignore#P`. What Dropbox does with it was not tested. (#264)
- A link is not followed, and a value that an attribute already has stays. (#264)

## [2.1.0] - (date unknown — please fill in)

### Changed
- Auto-detect and exclude build artifacts from Dropbox sync (node_modules, .build, *.xcodeproj, *.profraw, etc.) using com.dropbox.ignored xattr — Swift CLI with zero fork overhead
