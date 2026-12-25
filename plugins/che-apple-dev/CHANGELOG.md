# Changelog

All notable changes to this plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

This file starts with 1.3.0. For earlier versions, see the commits that changed this directory.

## [Unreleased]

## [1.3.0] - 2026-12-25

### Changed

- The five skills no longer pre-approve every Bash command, and `apple-oauth-setup` no longer pre-approves writing files. Without a question, Claude can still run `xcrun xctrace list devices` (`build-deploy`, `device-manage`), and `security find-identity -v -p codesigning` and `defaults read com.apple.dt.Xcode IDEProvisioningTeams` (`apple-oauth-setup`). Claude Code now asks before the other commands of the skills: `xcodegen`, `xcodebuild`, `xcrun devicectl`, copying or starting an app, and `pkill` (`build-deploy`, `debug-crash`, `device-manage`); `tccutil reset` and `sqlite3` (`device-manage`); `xcrun notarytool`, `safari-browser` and `make release-signed` (`apple-agreement-accept`); and AppleScript (`osascript`), `python3`, `pip install`, `mkdir` and copying a key (`apple-oauth-setup`). It can also ask before a shell command that reads files outside your project, such as the crash reports in `~/Library/Logs` (`debug-crash`) or the key in `~/Downloads` (`apple-oauth-setup`) (#147). This is in Manual mode; in auto mode a classifier decides.
- **Runs with `claude -p` can fail after this update.** Nobody can answer a question there, so Claude Code denies those commands, and a skill such as `build-deploy` stops at `xcodegen` or at its first build. Allow what a run needs, for example with `--allowedTools "Bash(xcodegen generate *),Bash(xcodebuild build *),Bash(xcrun devicectl device *)"` for an iOS device, or under `permissions.allow` in your settings.
