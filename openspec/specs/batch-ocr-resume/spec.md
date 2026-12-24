# batch-ocr-resume Specification

## Purpose

`batch-ocr` reads every PDF of a folder with bestOCR, on this Mac. `/batch-ocr-resume` runs the PDFs again that have no text yet, and `/batch-ocr-status` says how a run went. This spec says what the three commands get from the user, which PDFs are read, and which files change.

## Requirements

### Requirement: The commands take the folder of the PDFs

A session of `batch-ocr` is kept in the folder of its PDFs, so `/batch-ocr-resume` and `/batch-ocr-status` SHALL take that folder as their first argument. Without a folder, each of them SHALL tell Claude to ask the user for it. `/batch-ocr` and `/batch-ocr-resume` SHALL tell Claude to write the full path of the folder, without `~` or a variable, and to put it in single quotation marks, and to tell the user the reason of the script when it ends with status 2. Without a session id, `/batch-ocr-status` SHALL take the session whose log starts last, by the time in its first line and not by its name, because a person can choose the name. Of sessions with the same time, it SHALL take the one with the largest number behind the name. Before it reads a log, it SHALL look for symbolic links in place of `.batch-ocr`, of a session and of its log, because Claude would read files outside of the folder. With a link in place of `.batch-ocr` it SHALL stop and say so; a session that is a link, or whose log is one, SHALL not be read, and the user hears of it. It SHALL explain the lines of the log that `batch-ocr.sh` writes. The commands and the skill SHALL show only options that `batch-ocr.sh` takes.

#### Scenario: A person asks how a session went

- **WHEN** a person runs `/batch-ocr-status` with the folder, and with a session id or without one
- **THEN** Claude reads the log of that session, or of the newest one, in that folder

##### Example: arguments of the two commands

- **GIVEN** the files of the two commands
- **WHEN** the test reads the hint for the arguments, the calls that they show and, for `/batch-ocr` and `/batch-ocr-resume`, what they say about the path and about status 2
- **THEN** the folder comes first in all of them, each path of a session starts with it, and `/batch-ocr` and `/batch-ocr-resume` both say to write the full path in single quotation marks and to pass on the reason with status 2

##### Example: the newest session

- **GIVEN** a run with a variable that has no effect, and the text of `/batch-ocr-status`
- **WHEN** the test reads the first line of the log and the text
- **THEN** the line starts with a time, and the text says to read the first line of each log in the folder and to take the latest time, not the name, and with the same time the largest number behind the name

##### Example: symbolic links

- **GIVEN** a folder without a run; one with two sessions; one in which a third session is a symbolic link and the log of the first one too; and one whose `.batch-ocr` is a symbolic link
- **WHEN** the test runs the command that `/batch-ocr-status` shows for this, and reads the text
- **THEN** the command prints nothing in the first two cases, then the two links, and then `.batch-ocr` only; it comes before the logs are read, and the text says what to do in each case

##### Example: lines of the log

- **GIVEN** the log of a run in which one PDF worked and one failed, with a variable that has no effect, and the lines that `batch-ocr.sh` can write
- **WHEN** the test compares them with the table of `/batch-ocr-status`
- **THEN** the table has a row for each kind of line

##### Example: options that the texts show

- **GIVEN** the three commands and the skill
- **WHEN** the test reads the options in their hints and calls
- **THEN** the script takes each of them


<!-- @trace
source: idd-240-folder-of-sessions-is-a-link
updated: 2026-12-24
code:
  - docs/plugin-file-schemas.md
  - plugins/batch-ocr/skills/batch-ocr/SKILL.md
  - plugins/batch-ocr/commands/batch-ocr-status.md
  - plugins/batch-ocr/commands/batch-ocr-resume.md
  - plugins/batch-ocr/CHANGELOG.md
  - plugins/che-creative-suite/CHANGELOG.md
  - plugins/batch-ocr/scripts/batch-ocr.sh
  - plugins/batch-ocr/commands/batch-ocr.md
tests:
  - tests/batch-ocr/test_batch_ocr.py
  - tests/safari-browser/test_guidance.py
  - tests/repo/test_allowed_tools.py
-->

---
### Requirement: Each PDF of the folder is read once

`batch-ocr.sh` SHALL give each `*.pdf` of the folder that has no text yet to `bestocr run`, one at a time, and SHALL put the text next to it as `<name>.md`. A PDF whose `<name>.md` is not empty SHALL be skipped. `--resume` SHALL change nothing about this. The options `--engine`, `--dpi`, `--lang`, `--math`, `--doc-type`, `--document-class` and `--priority` SHALL reach `bestocr`. For `--parallel`, `--host`, `--remote-host` and `--model` the script SHALL stop with status 2 and say why they are gone, and it SHALL say in the log that their variables have no effect. A folder and a PDF SHALL work with any name that has no line break in it and does not start with `.` or `-`.

The script SHALL end with status 2, before it reads a PDF or writes a file, when it cannot use its arguments, the folder or the session. `.batch-ocr` SHALL be a folder and no symbolic link, because the log and the texts would go to where the link goes; the message SHALL say so. The name of a session has letters, digits, `-` and `_` only, and the folder has no session with that name yet. A session that the person does not name SHALL get the time of the start as its name, and `-2`, `-3` and so on behind it when that name is there.

#### Scenario: A person reads a folder of PDFs

- **WHEN** `batch-ocr.sh` runs for a folder
- **THEN** each PDF without a text is read, or nothing runs and a message says what is wrong

##### Example: each PDF once

- **GIVEN** a folder with a space in its name and two PDFs, and a third one that comes after the first run
- **WHEN** the folder runs twice
- **THEN** each of the three is read once, the log names the engine, and next to the PDFs there are only their texts

##### Example: options for bestocr

- **GIVEN** each of the options above, or `BATCH_OCR_ENGINE` and `BATCH_OCR_DPI`
- **WHEN** the folder runs
- **THEN** `bestocr` gets them

##### Example: options that are gone

| given | result |
|---|---|
| `--parallel`, `--host`, `--remote-host`, `--model` | status 2, and the reason for that option |
| `--dpi`, `--engine` or `--session` without a value, an unknown option | status 2 |
| the variables `BATCH_OCR_HOST` and `BATCH_OCR_PARALLEL` | a note for each, and the folder is read |

With status 2 no PDF is read and no file is written.

##### Example: sessions that cannot be used

- **GIVEN** the session `../x`, `run.1`, `a b`, one that is there or the name of a symbolic link to another folder, as an option or in `BATCH_OCR_SESSION_ID`; or a folder `.batch-ocr` that cannot be written
- **WHEN** the folder runs
- **THEN** the script ends with status 2 and names the session, no PDF is read, the session that is there has the same files, and the other folder is empty

##### Example: a symbolic link in place of .batch-ocr

- **GIVEN** `.batch-ocr` as a symbolic link to another folder, to nothing, or to itself, with a name for the session or without one
- **WHEN** `/batch-ocr` and `/batch-ocr-resume` run
- **THEN** the script ends with status 2 and says that `.batch-ocr` is a symbolic link, no PDF is read, no file is new in either folder, and the link is the same

##### Example: runs in the same second

- **GIVEN** three runs without a name for the session, which all start at 2026-05-07 14:30:12
- **WHEN** the folder runs
- **THEN** each run ends with status 0, and the sessions are `20260507-143012`, `20260507-143012-2` and `20260507-143012-3`. With the first of these names as an option or in `BATCH_OCR_SESSION_ID`, the script ends with status 2

##### Example: names of folders and PDFs

- **GIVEN** a folder and PDFs with quotation marks, spaces, `$`, `{}`, `*`, dots and a backslash in their names, with long names in Chinese, and one with the name of a file of the script
- **WHEN** the folder runs
- **THEN** each PDF has its own text

##### Example: no folder, a session id, or no PDF

| argument | what the script says |
|---|---|
| none | its usage |
| `20260507-1430` | that it is not a directory |
| a folder without a PDF | that there is none |

In each case it ends with status 2, and it reads nothing and writes no file.


<!-- @trace
source: idd-240-folder-of-sessions-is-a-link
updated: 2026-12-24
code:
  - docs/plugin-file-schemas.md
  - plugins/batch-ocr/skills/batch-ocr/SKILL.md
  - plugins/batch-ocr/commands/batch-ocr-status.md
  - plugins/batch-ocr/commands/batch-ocr-resume.md
  - plugins/batch-ocr/CHANGELOG.md
  - plugins/che-creative-suite/CHANGELOG.md
  - plugins/batch-ocr/scripts/batch-ocr.sh
  - plugins/batch-ocr/commands/batch-ocr.md
tests:
  - tests/batch-ocr/test_batch_ocr.py
  - tests/safari-browser/test_guidance.py
  - tests/repo/test_allowed_tools.py
-->

---
### Requirement: bestocr is there before anything starts

Before it writes a file, `batch-ocr.sh` SHALL check that `bestocr` can run: the one on `PATH`, or else `~/bin/bestocr`. When it cannot, the script SHALL end with status 3 and print how to install it: the download to a new file, the comparison of the checksums, and then the move into its place. The script SHALL NOT install anything itself.

#### Scenario: bestocr cannot run

- **WHEN** `batch-ocr.sh` starts
- **THEN** it goes on with a `bestocr` that can run, or stops and says how to install one

##### Example: not installed, and not able to start

- **GIVEN** a Mac with `bestocr-mcp` only, or with a `bestocr` that ends with an error
- **WHEN** the folder runs
- **THEN** the script ends with status 3, prints the address of the release and of the checksum, and the folder holds nothing new

##### Example: in ~/bin only

- **GIVEN** `~/bin/bestocr`, and no `~/bin` on `PATH`
- **WHEN** the folder runs
- **THEN** the PDFs are read with it


<!-- @trace
source: idd-228-batch-ocr-uses-bestocr
updated: 2026-12-24
code:
  - docs/plugin-file-schemas.md
  - plugins/batch-ocr/skills/batch-ocr/SKILL.md
  - plugins/batch-ocr/commands/batch-ocr-status.md
  - plugins/batch-ocr/commands/batch-ocr-resume.md
  - plugins/batch-ocr/CHANGELOG.md
  - plugins/che-creative-suite/CHANGELOG.md
  - plugins/batch-ocr/scripts/batch-ocr.sh
  - plugins/batch-ocr/commands/batch-ocr.md
tests:
  - tests/batch-ocr/test_batch_ocr.py
  - tests/safari-browser/test_guidance.py
  - tests/repo/test_allowed_tools.py
-->

---
### Requirement: The pages stay on this Mac

The `cloud.*` engines of bestOCR send pages to a provider. `batch-ocr.sh` SHALL take only `auto`, `vision`, `tesseract`, `ext.*`, `vlm.*` and `doc.*` as an engine, and SHALL end with status 2 for any other. It SHALL remove `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` and `GEMINI_API_KEY` from what `bestocr` gets. When `bestocr` names no engine for a text, or one that is not in this list, the script SHALL stop, not use that text and read no other PDF.

#### Scenario: No page leaves this Mac

- **WHEN** `batch-ocr.sh` runs `bestocr`
- **THEN** no engine that sends pages away is used

##### Example: engines that are asked for

- **GIVEN** `cloud.claude`, `cloud.openai`, `cloud.gemini`, `Cloud.claude`, `cloud`, `new-engine`, `auto2`, `ext.` or nothing as the engine, as an option or in `BATCH_OCR_ENGINE`
- **WHEN** the folder runs
- **THEN** the script ends with status 2 before it reads a PDF. An empty variable counts as not given

##### Example: keys of the providers

- **GIVEN** the three keys in the environment, and no engine asked for
- **WHEN** the folder runs
- **THEN** `bestocr` gets the engine `auto` and none of the keys

##### Example: an answer of an engine that is not on this Mac

- **GIVEN** two PDFs, and a `bestocr` that says it used `cloud.new`, `Cloud.new` or `new-engine`, or that names no engine
- **WHEN** the folder runs
- **THEN** the script stops after the first PDF with status 1, and neither PDF has a text


<!-- @trace
source: idd-228-batch-ocr-uses-bestocr
updated: 2026-12-24
code:
  - docs/plugin-file-schemas.md
  - plugins/batch-ocr/skills/batch-ocr/SKILL.md
  - plugins/batch-ocr/commands/batch-ocr-status.md
  - plugins/batch-ocr/commands/batch-ocr-resume.md
  - plugins/batch-ocr/CHANGELOG.md
  - plugins/che-creative-suite/CHANGELOG.md
  - plugins/batch-ocr/scripts/batch-ocr.sh
  - plugins/batch-ocr/commands/batch-ocr.md
tests:
  - tests/batch-ocr/test_batch_ocr.py
  - tests/safari-browser/test_guidance.py
  - tests/repo/test_allowed_tools.py
-->

---
### Requirement: A PDF has all of its text or none

`batch-ocr.sh` SHALL put `<name>.md` into its place only after `bestocr` ended well for the whole PDF and the text holds more than separators. PDFs that failed SHALL be tried once more after all others, and the log SHALL say how many. A PDF that failed twice SHALL have no `<name>.md`, SHALL be named at the end together with the folder to run again, and SHALL give status 1. When `bestocr` warns that a text repeats itself, the log SHALL say so.

#### Scenario: A PDF fails

- **WHEN** `bestocr` fails for a PDF, or finds no text in it
- **THEN** the PDF is tried again, and without a text it does not count as done

##### Example: the second try works

- **GIVEN** two PDFs, and a `bestocr` that fails for the first one once and leaves half of a text
- **WHEN** the folder runs
- **THEN** the first PDF is read again after the second one, its text is whole, the status is 0, and the log gives the reason of the failure

##### Example: both tries fail

- **GIVEN** two PDFs, and a `bestocr` that fails for the first one twice
- **WHEN** the folder runs, and then `/batch-ocr-resume` runs with that folder
- **THEN** the first run ends with status 1, names the PDF and the folder, and leaves a text for the second PDF only. The second run reads only the PDF that failed, and there are two sessions in the folder

##### Example: no text

- **GIVEN** a `bestocr` that writes nothing, or separators of pages only
- **WHEN** the folder runs
- **THEN** the PDFs count as failed, and they have no `<name>.md`

##### Example: a text that repeats itself

- **GIVEN** a `bestocr` that warns that a page repeats itself
- **WHEN** the folder runs
- **THEN** the line of that PDF in the log says so


<!-- @trace
source: idd-228-batch-ocr-uses-bestocr
updated: 2026-12-24
code:
  - docs/plugin-file-schemas.md
  - plugins/batch-ocr/skills/batch-ocr/SKILL.md
  - plugins/batch-ocr/commands/batch-ocr-status.md
  - plugins/batch-ocr/commands/batch-ocr-resume.md
  - plugins/batch-ocr/CHANGELOG.md
  - plugins/che-creative-suite/CHANGELOG.md
  - plugins/batch-ocr/scripts/batch-ocr.sh
  - plugins/batch-ocr/commands/batch-ocr.md
tests:
  - tests/batch-ocr/test_batch_ocr.py
  - tests/safari-browser/test_guidance.py
  - tests/repo/test_allowed_tools.py
-->

---
### Requirement: Files that are there do not change

`batch-ocr.sh` SHALL write only `<name>.md` for a PDF without a text, and its own files in `.batch-ocr/<session-id>/`. It SHALL NOT delete or rename a file of the user, or overwrite one that is not empty: not a text that comes while the PDF is read, not a symbolic link, not the images and texts of pages that an older version left, and not an earlier session. A PDF whose `<name>.md` is a symbolic link to a file that is empty or not there SHALL count as failed, and `bestocr` SHALL NOT read it. When such a link comes while the PDF is read, the PDF SHALL count as failed too, and the log SHALL say where the text is.

An older version put the text of a PDF together from `<name>/page-<number>.png.md`. When a page has an image but no text, or a text that is newer than `<name>.md`, while at least one page has a text and no earlier session put `<name>.md` into its place, the log SHALL name `<name>.md` and these pages, and say how to read the PDF again.

#### Scenario: Files of the user and of an older version

- **WHEN** a folder holds other files, or files of an older version
- **THEN** they are the same after the run

##### Example: files that are there

- **GIVEN** a text for one PDF, images such as `a/split-2024-results.png`, `a/split-1.png` and `a/page-1.png` next to `a.pdf`, notes, and a session of an older version
- **WHEN** `/batch-ocr` and `/batch-ocr-resume` run
- **THEN** each of these files has the same content, and only `a.md` is new

##### Example: a text that comes during the run

- **GIVEN** a `<name>.md` that is written while `bestocr` reads the PDF
- **WHEN** `bestocr` ends
- **THEN** that file stays, and the log says where the other text is

##### Example: a symbolic link without a text

- **GIVEN** `a.md` that links to a file that is not there, and `b.md` that links to an empty file
- **WHEN** the folder runs
- **THEN** the status is 1, the log says why, `bestocr` reads neither PDF, and both links are the same

##### Example: a symbolic link that comes during the run

- **GIVEN** a link `a.md` to a file that is not there, or to an empty file, that is made while `bestocr` reads `a.pdf`
- **WHEN** `bestocr` ends
- **THEN** the status is 1, `bestocr` reads the PDF once, the link and its target are the same, and the log names the link and the place of the text

##### Example: a text that lacks pages

- **GIVEN** `a.md` of an older version, page 2 without a text, and a text of page 3 that is newer than `a.md`
- **WHEN** the folder runs
- **THEN** the log names `a.md` with pages 2 and 3, and no file changes. It names nothing after `a.md` was moved away and the PDF was read again, when all texts of the pages are older than `a.md`, or when there are images but no text of a page

<!-- @trace
source: idd-236-sessions-and-links
updated: 2026-12-24
code:
  - docs/plugin-file-schemas.md
  - plugins/batch-ocr/skills/batch-ocr/SKILL.md
  - plugins/batch-ocr/commands/batch-ocr-status.md
  - plugins/batch-ocr/commands/batch-ocr-resume.md
  - plugins/batch-ocr/CHANGELOG.md
  - plugins/che-creative-suite/CHANGELOG.md
  - plugins/batch-ocr/scripts/batch-ocr.sh
  - plugins/batch-ocr/commands/batch-ocr.md
tests:
  - tests/batch-ocr/test_batch_ocr.py
  - tests/safari-browser/test_guidance.py
  - tests/repo/test_allowed_tools.py
-->