# Changelog

All notable changes to this plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

This file starts with 2.14.0. For earlier versions, see the commits that changed this directory.

## [Unreleased]

## [2.19.0] - 2027-01-02

### Changed

- **The skills are written for version 3.0.0 of `safari-browser`**, and mark what differs in 2.9.0. An agent that follows them opens a page behind what you are doing, uses the two flags that `open` prints in every later command, and asks before it changes what one of your windows shows. The examples name their tab; without one a command that changes a page is refused in 3.0.0.
- The main skill states the other changes of 3.0.0 that an agent meets: `click`, `fill` and similar commands fail when the page gives no answer, `exec` ends with 1 when a step failed, and `$name` in the code of `js` is a string.
- The question before `--native` and `--allow-hid` says that Safari comes to the front and that you should not type or copy until it is done. It said that the command uses the keyboard, which 3.0.0 does not do.
- You are asked before `dialog save-pdf` of 3.0.0, which writes a file. The main skill pre-approves `dialog list` and `dialog dismiss` only, and `settings show`, which only reads. `safari-plaud-upload` and `safari-github-star` pre-approve `documents`, which lists the open tabs.
- With 2.9.0 the agent opens its tab with `--window-id`, which keeps Safari behind. The tab still becomes the one that the window shows, and the agent says so first.
- The agent looks for a dialog in the window of its own tab, and leaves one that is not clearly from its page to you. It closes its tab when nobody needs it any more.

### Added

- When the latest release has another first number than the installed program, the session start adds a line: scripts can need changes, with the address of the changelog.
- The main skill names `dialog dismiss --cancel`, `dialog save-pdf`, `settings show`, `--pacing cauchy` and `setup` of 3.0.0, and says what to do with a page that stays empty because nobody sees it.

### Fixed

- `safari-plaud-upload` waited with `wait --for-text`, which no version has, so the step always failed; its `--timeout 120` was 120 milliseconds. It also told Claude to give `--url` and `--window` together, which is an error.
- `safari-github-star` looked for the sign-in link before the page had loaded, and could take you for logged in. `safari-plaud-upload` did not say that `--url plaud` also finds the Plaud tab of another person's profile.
- The fallback of `safari-github-star` for the Star button had no quotes around its selector, and failed.
- The main skill said that `close`, `screenshot`, `pdf` and `upload --native` take only `--window`. They take every flag that names a tab, in 2.9.0 as well.

## [2.18.2] - 2026-12-30

### Fixed

- **You are asked before `tab focus --foreground` as well** (#246), from the Bash tool and from the tools of `safari-browser mcp`. It brought Safari to the front without a question. The same goes for a call such as `tab 2 --profile focus --foreground`, in which the hook took the name of the profile for a subcommand.
- You are also asked when the command looks the program up, as in `$(command -v safari-browser)` or `$(which safari-browser)`.
- A long command with one of the flags in it no longer keeps the hook busy for seconds. At about 30 KB it could pass the limit of 10 seconds that the hook has, and the question could be lost.
- The main skill says what the hook does not ask about: version 2.9.0 of the program brings Safari to the front without a flag too, for `open`, for `tab new`, and for `upload` without `--js` when Accessibility is granted. Its examples of `upload` name `--js` or `--native` now; the plain form opens the file dialog in that version.

## [2.18.1] - 2026-12-30

### Fixed

- `safari-plaud-upload` no longer says that it starts a Plaud transcription. Its description now ends with "Upload only: it does not start transcription.", the skill says that it stops after the upload and names what the user still has to press, and its Verification expects Ready to generate and tells Claude to report "uploaded", not "transcribing" or "transcribed" unless the page shows that status. An upload that still shows progress does not count as uploaded. The example in `CONTRIBUTING-PLAYBOOKS.md` shows the new description. The steps and the commands that the skill runs are unchanged (#132).

## [2.18.0] - 2026-12-30

### Changed

- `forms-fill` gives the file to the Picker of a Google Form itself when the page may read the Picker (PsychQuant/safari-browser#397). It took every file question to the user before. It tries once, checks on the page that the form took the file, and hands over in every other case. It needs a version of the program with `upload --js --frame`; an older one hands over as before.
- The main skill says what `save-pdf` does with a tab that a service worker controls, and when `--allow-service-worker` is for it (PsychQuant/safari-browser#394).
- `forms-fill` pre-approves `upload`, as the main skill does. It uploads only a file that you named, when your request allows it.

## [2.17.0] - 2026-12-30

### Added

- The main skill reads your preferred Safari profile before its first command (#280). It is what `safari-browser config` prints; without one, Claude asks which profile is yours. It does not guess, and it does not list the windows for it. Older versions of the program have no such setting.
- The main skill says when a script is worth a name, where to save it, and what a script must not hold (#280): `safari-browser script`, in the versions that have it.

### Changed

- The main skill says to work in a tab of its own and to name it in each command, because a profile does not say which window.
- It says that `pdf-cache` stops on the cache of a newer Safari, and to use `save-pdf` then.

## [2.16.0] - 2026-12-28

### Added

- **You are asked before a command uses a flag that brings Safari to the front** (#246). A command of Claude with `--foreground`, `--native` or `--allow-hid` runs only after you allow it, for the Bash tool and for the tools of `safari-browser mcp`. You are asked in bypass-permissions mode too, except for a command that also writes below `~/.claude`: Claude Code runs that one without the question. Where nobody can answer, the command does not run, and Claude reads the reason. Every other command runs as before; you can be asked once too often when the flag stands elsewhere in the same command.

### Changed

- `safari-plaud-upload` attaches a file of up to 10 MB without a file dialog. It took the dialog first, which brings Safari to the front. It also clicks the upload button only when the page has no file field yet and you agreed, because that click can open a dialog.

## [2.15.0] - 2026-12-28

### Changed

- **`safari-google-fill` is `forms-fill` now** (PsychQuant/safari-browser#290). It has steps of its own for Google Forms and for ordinary HTML forms: which command fills which field, how each answer is read back, and how the page that answers is read. A CAPTCHA goes to you, together with the button that sends the form, and so do a password, a list with several choices and a dropdown of Google Forms. If you allowed the old name in your settings, allow the new one.
- `forms-fill` pre-approves the subcommands of its own steps. Beside those of the old skill these are `get`, `is`, `select` and `wait`.

### Fixed

- The step that fills a text question of a Google Form runs in bash: an apostrophe in its check of the answer kept bash from running any of it.
- `safari-plaud-upload` no longer names two skills that were retired (PsychQuant/safari-browser#275). It says that no skill reads the status at present, and that `plaud-mcp-connector:plaud-download` downloads transcripts.

## [2.14.0] - 2026-12-25

### Added

- The session start says when there is a newer release of `safari-browser` than the installed one. The hook asks github.com once a day at most, for 3 seconds at most, and keeps the answer in `~/.cache/safari-browser/latest-release`. It only prints a line and never updates by itself (#155).
- `SAFARI_BROWSER_SOURCE_DIR` tells the hook where your source checkout is, when it is not `~/Developer/safari-browser` (#167).
- The skill says where to look for a file that you saved (the download folder, and the temporary folder that Safari uses when you open a PDF in another app), and how to look at the Safari window with `orca` when it cannot read the page (#249).

### Changed

- The four skills no longer pre-approve every `safari-browser` command. `safari-browser` pre-approves the subcommands that act in Safari or read its data; `safari-github-star`, `safari-google-fill` and `safari-plaud-upload` pre-approve only the ones of their own steps. Claude Code now asks before `js`, `exec`, `screenshot`, `save-image`, `save-pdf`, `pdf`, `pdf-cache get`, `self-update`, `setup`, `daemon` and `mcp`: they can write a file, run code in the page or change the installation (#147). In the other three skills, Claude Code also asks before a subcommand that they do not pre-approve, for example `open` in `safari-google-fill`. This is in Manual mode; in auto mode a classifier decides.
- **Runs with `claude -p` can fail after this update.** Nobody can answer a question there, so Claude Code denies those subcommands. `safari-github-star` uses `js` in its steps. Allow what a run needs, for example with `--allowedTools "Bash(safari-browser js *),Bash(safari-browser screenshot *)"`, or under `permissions.allow` in your settings.
- For pauses between requests, the skill uses `safari-browser wait --jitter cauchy` in place of a `sleep` with a time from Python. It needs `safari-browser` v2.7.0 or later; an older one refuses the option (#134).

### Fixed

- The hook prints a clone command only for a place that git can clone into, and otherwise says why not (#203, #205, #212).
- The hook also finds a checkout that is a linked worktree of git (#167).
- The hook reads the times of files correctly when the `stat` and `date` of GNU coreutils come first in `PATH` (#208).
