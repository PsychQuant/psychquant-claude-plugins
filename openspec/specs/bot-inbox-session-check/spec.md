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

The hook `inbox-check.sh` and the scripts `inbox-daemon.sh` and `inbox-install.sh` SHALL use file names, settings and the content of the files of the project as data only. No part of them SHALL run as code in Python, AppleScript or bash, and Python SHALL load no module from the project. Settings that cannot be read SHALL count as not set.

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

##### Example: settings that cannot be read

- **GIVEN** a settings file that is empty, a list, or no JSON, and two items in `.bot-inbox-pending.json`
- **WHEN** the hook runs
- **THEN** it names two items

#### Scenario: The background check runs

- **WHEN** `inbox-daemon.sh` checks the inbox
- **THEN** its request holds the settings of the project as they are

##### Example: settings reach the background check

- **GIVEN** settings with a numeric group, a repository, a numeric bot user and a member with an apostrophe in the name, in a project that holds a file `json.py`
- **WHEN** the background check runs
- **THEN** the request names all four, and `json.py` does not run

##### Example: what the offset file holds

| content | first message asked for |
|---|---|
| `41` | 42 |
| `0041` | 42 |
| `a[$(touch RAN)]` | 1 |
| empty | 1 |
| `4 1` | 1 |

##### Example: notification

- **GIVEN** a project whose name holds double quotes, and a background check that finds two items
- **WHEN** it shows a notification
- **THEN** the notification has the number and the name of the project, and the name is no part of the AppleScript program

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

- **GIVEN** a project whose inbox was never checked
- **WHEN** the hook runs
- **THEN** the output names the skill `inbox-pipeline`, and the plugin holds `skills/inbox-pipeline/SKILL.md` with that name
