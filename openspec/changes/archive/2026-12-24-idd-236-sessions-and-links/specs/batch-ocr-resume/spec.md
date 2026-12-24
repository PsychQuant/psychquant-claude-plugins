## MODIFIED Requirements

### Requirement: The commands take the folder of the PDFs

A session of `batch-ocr` is kept in the folder of its PDFs, so `/batch-ocr-resume` and `/batch-ocr-status` SHALL take that folder as their first argument. Without a folder, each of them SHALL tell Claude to ask the user for it. `/batch-ocr` and `/batch-ocr-resume` SHALL tell Claude to write the full path of the folder, without `~` or a variable, and to put it in single quotation marks. Without a session id, `/batch-ocr-status` SHALL take the session whose log starts last, by the time in its first line and not by its name, because a person can choose the name. It SHALL explain the lines of the log that `batch-ocr.sh` writes. The commands and the skill SHALL show only options that `batch-ocr.sh` takes.

#### Scenario: A person asks how a session went

- **WHEN** a person runs `/batch-ocr-status` with the folder, and with a session id or without one
- **THEN** Claude reads the log of that session, or of the newest one, in that folder

##### Example: arguments of the two commands

- **GIVEN** the files of the two commands
- **WHEN** the test reads the hint for the arguments and the calls that they show
- **THEN** the folder comes first in all of them, and each path of a session starts with it

##### Example: the newest session

- **GIVEN** a run with a variable that has no effect, and the text of `/batch-ocr-status`
- **WHEN** the test reads the first line of the log and the text
- **THEN** the line starts with a time, and the text says to read the first line of each log in the folder and to take the latest time, not the name

##### Example: lines of the log

- **GIVEN** the log of a run in which one PDF worked and one failed, with a variable that has no effect, and the lines that `batch-ocr.sh` can write
- **WHEN** the test compares them with the table of `/batch-ocr-status`
- **THEN** the table has a row for each kind of line

##### Example: options that the texts show

- **GIVEN** the three commands and the skill
- **WHEN** the test reads the options in their hints and calls
- **THEN** the script takes each of them

---
### Requirement: Each PDF of the folder is read once

`batch-ocr.sh` SHALL give each `*.pdf` of the folder that has no text yet to `bestocr run`, one at a time, and SHALL put the text next to it as `<name>.md`. A PDF whose `<name>.md` is not empty SHALL be skipped. `--resume` SHALL change nothing about this. The options `--engine`, `--dpi`, `--lang`, `--math`, `--doc-type`, `--document-class` and `--priority` SHALL reach `bestocr`. For `--parallel`, `--host`, `--remote-host` and `--model` the script SHALL stop with status 2 and say why they are gone, and it SHALL say in the log that their variables have no effect. A folder and a PDF SHALL work with any name that has no line break in it and does not start with `.` or `-`.

The script SHALL end with status 2, before it reads a PDF or writes a file, when it cannot use its arguments, the folder or the session. The name of a session has letters, digits, `-` and `_` only, and the folder has no session with that name yet. A session that the person does not name SHALL get the time of the start as its name, and `-2`, `-3` and so on behind it when that name is there.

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

- **GIVEN** the session `../x`, `run.1`, `a b` or one that is there, as an option or in `BATCH_OCR_SESSION_ID`; or a folder `.batch-ocr` that cannot be written
- **WHEN** the folder runs
- **THEN** the script ends with status 2 and names the session, no PDF is read, and the session that is there has the same files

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
