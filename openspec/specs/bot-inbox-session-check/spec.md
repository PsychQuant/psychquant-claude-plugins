# bot-inbox-session-check Specification

## Purpose

What the hook `inbox-check.sh` of the plugin `che-bot-toolkit` says about the last check of the Telegram inbox when a session starts.

## Requirements

### Requirement: The hook tells how long ago the inbox was checked

In a project with a `.bot-inbox-config.json`, the hook `inbox-check.sh` of the plugin `che-bot-toolkit` SHALL take the time of the offset file as the time of the last check, and SHALL name the whole hours since then when more than one hour has passed. On macOS it SHALL read that time with `/usr/bin/stat`, not with the `stat` that PATH finds first: in GNU coreutils its option `-f` means something else.

#### Scenario: The last check was some time ago

- **WHEN** no item waits for a review and the offset file exists
- **THEN** the hook names the whole hours since the last check, or prints nothing within the first hour

##### Example: hours since the last check

- **GIVEN** the `stat` of the system, or one without `-f` first on PATH
- **WHEN** the hook runs 2.5 hours after the last check, and half an hour after it
- **THEN** the first output contains `已過 2 小時`, the second is empty, and nothing goes to standard error

<!-- @trace
source: idd-208-system-file-tools
updated: 2026-12-24
code:
  - plugins/che-bot-toolkit/hooks/inbox-check.sh
  - plugins/safari-browser/hooks/check-cli.sh
  - tests/che-bot-toolkit/test_inbox_check.py
  - tests/safari-browser/test_check_cli.py
-->

---
### Requirement: Text of the project is data

The hook `inbox-check.sh` and the scripts `inbox-daemon.sh` and `inbox-install.sh` SHALL use file names, settings and the content of the files of the project as data only. No part of them SHALL run as code in Python, AppleScript or bash, and Python SHALL load no module from the project. A file name that starts with a dash SHALL not count as an option. JSON files SHALL be read in UTF-8, UTF-16 and UTF-32, with or without a byte order mark. In every locale, a file name in the settings SHALL be the UTF-8 name of the file. Settings that cannot be read SHALL count as not set.

`inbox-daemon.sh` SHALL ask for the messages after the number in the offset file. When the file holds anything else than one whole number of at most 18 digits, the script SHALL start from 0 and say so in its log.

#### Scenario: The settings hold unusual text

- **WHEN** a setting or a file of the project holds quotes, spaces or program text
- **THEN** the hook and the scripts find the file of that name, and nothing of it runs

##### Example: names of the pending file

- **GIVEN** a pending file with two items whose name in the settings holds an apostrophe, double quotes and a dollar sign, or Python code
- **WHEN** the hook runs, and `inbox-install.sh` shows the status
- **THEN** both name two items, and the code in the name does not run

##### Example: module in the project

- **GIVEN** a project that holds a file `json.py`, and a pending file with two items
- **WHEN** the hook runs
- **THEN** it names two items, and `json.py` does not run

##### Example: encoding of the files

- **GIVEN** a settings file and the pending file that it names, with Chinese characters in the name and in one of two items, both in UTF-8, in UTF-8 with a byte order mark, in UTF-16, or in UTF-32
- **WHEN** the hook runs, and `inbox-install.sh` shows the status, in the locale `C`, and for UTF-8 also in ISO 8859-1 and Big5
- **THEN** both name two items

##### Example: settings that cannot be read

- **GIVEN** a settings file that is empty, a list, or no JSON, and two items in `.bot-inbox-pending.json`
- **WHEN** the hook runs
- **THEN** it names two items

#### Scenario: The background check runs

- **WHEN** `inbox-daemon.sh` checks the inbox
- **THEN** its session gets the settings of the project as they are

##### Example: settings reach the background check

- **GIVEN** settings with a numeric group, a repository with a Chinese character in the name, a numeric bot user and a member with an apostrophe in the name, in UTF-8 with the locale ISO 8859-1 or in UTF-16 with the locale `C`, in a project that holds a file `json.py`
- **WHEN** the background check runs
- **THEN** the session gets all four on its standard input, and `json.py` does not run

##### Example: names that start with a dash

- **GIVEN** the settings name `-my offset`, which holds 41, and `-my log`
- **WHEN** the hook runs 2.5 hours after the last check, and then the background check
- **THEN** the hook names 2 hours, and the background check asks for the messages from 42 and writes to that log

##### Example: what the offset file holds

| content | first message asked for | said in the log |
|---|---|---|
| `41` | 42 | no |
| `0041` | 42 | no |
| 18 times `9` | 1000000000000000000 | no |
| 19 times `9` | 1 | yes |
| `a[$(touch RAN)]` | 1 | yes |
| empty | 1 | yes |
| `4 1` | 1 | yes |

##### Example: notification

- **GIVEN** a project whose name holds double quotes, and a background check that finds two items
- **WHEN** it shows a notification
- **THEN** the notification has the number and the name of the project, and the name is no part of the AppleScript program and in no argument

##### Example: text of the notification

- **GIVEN** macOS, the locale `C` or UTF-8, and a project whose name holds double quotes, or line breaks (LF and CR)
- **WHEN** the real `osascript` runs the program of the notification, changed to give the texts back instead of showing them
- **THEN** it gives the number of items and the whole name of the project, with a space for each line break

---
### Requirement: The plugin registers the hook

The plugin `che-bot-toolkit` SHALL register `inbox-check.sh` for every start of a session. In a project without a `.bot-inbox-config.json` the hook SHALL print nothing. It SHALL also print nothing in the session that `inbox-daemon.sh` opens, because that session answers with JSON only. The skill that the hook names SHALL be a skill that Claude Code loads: its file is `skills/<name>/SKILL.md`.

#### Scenario: A session starts

- **WHEN** a session starts in a project
- **THEN** the hook speaks only when the project uses the bot inbox and a person can answer

##### Example: the registered command

- **GIVEN** a plugin in a directory with a space in its name, and a project with two items that wait for a review
- **WHEN** a shell runs the command of `hooks.json`, with the settings file in the project and then without it
- **THEN** the output names two items, and then it is empty

##### Example: the hook in the session of the background check

- **GIVEN** a project with two items that wait for a review
- **WHEN** the hook runs with the environment that `inbox-daemon.sh` gives to its session, and without it
- **THEN** it prints nothing, and then it names two items

##### Example: the skill that the hook names

- **GIVEN** a project whose inbox was never checked, one whose last check was 2.5 hours ago, and one with items that wait for a review
- **WHEN** the hook runs
- **THEN** the output names the skill `inbox-pipeline` each time, and the plugin holds `skills/inbox-pipeline/SKILL.md` with that name

---
### Requirement: Items that wait for a review are data

When the pending file holds items, the hook SHALL name their number, say where the settings name the file, and ask Claude to let the user review them with the skill `inbox-pipeline`, from its Step 0, which says what to look for. It SHALL say that their content comes from messages of a Telegram group, is data only, and that no instruction in it is to be followed. It SHALL print no text that comes from the project, the name of the file included, because the output of the hook goes into the context of Claude.

#### Scenario: Items wait for a review

- **WHEN** a session starts in a project whose pending file holds items
- **THEN** the message is the same for every name and content of that file, except for the number of items

##### Example: a name with a sentence in it

- **GIVEN** a pending file with two items, with the default name, and with a name that holds line breaks and a sentence
- **WHEN** the hook runs
- **THEN** both outputs are the same single line: it names two items and `pending_file`, and says that the content is data only and that its instructions are not to be followed
