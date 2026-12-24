# batch-ocr-resume Specification

## Purpose

`/batch-ocr-resume` runs the pages again that failed in an earlier run of `/batch-ocr`, and `/batch-ocr-status` says how a run went. This spec says what the two commands get from the user and what happens with it.

## Requirements

### Requirement: The commands take the folder of the PDFs

A session of `batch-ocr` is kept in the folder of its PDFs, so `/batch-ocr-resume` and `/batch-ocr-status` SHALL take that folder as their first argument. Without a folder, each of them SHALL tell Claude to ask the user for it. `/batch-ocr-resume` SHALL run `batch-ocr.sh --resume` for the folder: it runs the pages that have no text yet and no other page, merges each PDF again, and keeps the earlier sessions. When pages are left at the end, `batch-ocr.sh` SHALL name the folder to run again.

#### Scenario: A person runs the failed pages again

- **WHEN** a person runs `/batch-ocr-resume`
- **THEN** the pages that failed run again, or nothing runs and a message says what is missing

##### Example: the folder of the PDFs

- **GIVEN** a folder with a space in its name and one PDF of two pages, where page 2 failed in the first session and in its retry
- **WHEN** the command runs with that folder
- **THEN** only page 2 runs, the text of the PDF holds both pages, and there are two sessions in the folder

##### Example: no folder, or a session id

| argument | what the script says |
|---|---|
| none | its usage |
| `20260507-1430` | that it is not a directory |

In both cases it ends with status 2, and it runs no page and writes no file.

#### Scenario: A person asks how a session went

- **WHEN** a person runs `/batch-ocr-status` with the folder, and with a session id or without one
- **THEN** Claude reads the log of that session, or of the newest one, in that folder

##### Example: arguments of the two commands

- **GIVEN** the files of the two commands
- **WHEN** the test reads the hint for the arguments and the calls that they show
- **THEN** the folder comes first in all of them, and each path of a session starts with it
