## MODIFIED Requirements

### Requirement: The commands take the folder of the PDFs

A session of `batch-ocr` is kept in the folder of its PDFs, so `/batch-ocr-resume` and `/batch-ocr-status` SHALL take that folder as their first argument. Without a folder, each of them SHALL tell Claude to ask the user for it. `/batch-ocr` and `/batch-ocr-resume` SHALL tell Claude to write the full path of the folder, without `~` or a variable, and to put it in single quotation marks. Without a session id, `/batch-ocr-status` SHALL take the session whose log starts last, by the time in its first line and not by its name, because a person can choose the name. Of sessions with the same time, it SHALL take the one with the largest number behind the name. Before it reads a log, it SHALL look for symbolic links in place of `.batch-ocr`, of a session and of its log, because Claude would read files outside of the folder. With a link in place of `.batch-ocr` it SHALL stop and say so; a session that is a link, or whose log is one, SHALL not be read, and the user hears of it. It SHALL explain the lines of the log that `batch-ocr.sh` writes. The commands and the skill SHALL show only options that `batch-ocr.sh` takes.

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
