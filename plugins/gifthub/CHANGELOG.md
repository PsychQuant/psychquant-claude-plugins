# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> ⚠ This file was bootstrapped by `changelog-tools:changelog-init` from the
> `plugin.json` description field. Section categorization is best-effort —
> review and refine `Added` / `Changed` / `Fixed` etc. as needed.

## [Unreleased]

## [1.3.0] - 2026-12-25

### Changed
- `gfh-status` and `gfh-import` no longer pre-approve every Bash command. Claude Code asks before `gws`, `gfh link`, `gfh pull` and, when you want the file staged, `git add`. (#147) This is in Manual mode; in auto mode a classifier decides.
- **Runs with `claude -p` can fail after this update.** Nobody can answer a question there, so Claude Code denies those commands, and `gfh-import` cannot import a file. Allow what a run needs, for example with `--allowedTools "Bash(gws drive files *),Bash(gfh link *),Bash(gfh pull *),Bash(git add *)"`, or under `permissions.allow` in your settings.

### Fixed

- SessionStart hook 詢問 `gfh` 的版本，2 秒後 `gfh` 還在跑就結束它。原本 session 會等到它自己結束 (#200)。
- 查最新版本時只認 github.com 的網址。網路把請求轉到別的主機時，原本可能提示一個不存在的版本 (#209)。

## [1.2.2] - 2026-12-24

### Fixed
- 安裝與更新 `gfh` 的指令改成換上新檔，不再寫進原本的檔案。寫進執行中的 `gfh`，之後啟動的 `gfh` 會被 macOS 終止。編譯後自動安裝的 hook 也一樣。(#171)
- `gfh` 在但讀不到版本時，hook 會說明它可能壞了，並印出重新安裝的指令。照舊指令更新而壞掉的 `gfh` 可以這樣修好。(#173)
- 只有 release 比本機新時才提示更新；剛發布時不會再建議換回舊版。(#180)
- `~/.curlrc` 有 `fail-with-body`、`no-clobber` 這類設定時，印出的安裝指令也能用。(#175)
- 查最新版本不再使用 GitHub API；它的額度由同一個網路的人共用。(#170)

## [1.2.0] - 2026-05-10

### Changed
- **Detect v2 config layout `.claude/.gfs/config.json` first，fallback v1 `.gfh.json`**（與 [`PsychQuant/GiftHub#17`](https://github.com/PsychQuant/GiftHub/issues/17) 配對）
  - `hooks/session-start.sh`：改 detection logic，inject context 含 `Layout: v1|v2 (path)` 標示
  - `skills/gfh-import/SKILL.md`：Prerequisites + Step 1 read config 用 v2 priority chain
  - `plugin.json` description 同步描述

### Coordinated upstream
- 對應 GiftHub CLI v0.4.0+ 把 default config 寫到 `.claude/.gfs/`。Plugin v1.2 backward-compat 兩 layout，consumer 升 gfh 與 plugin 不需特定順序。

## [1.1.0] - (date unknown — please fill in)

### Changed
- GiftHub CLI integration — auto-detect .gfh.json, inject usage context, auto-install after build
