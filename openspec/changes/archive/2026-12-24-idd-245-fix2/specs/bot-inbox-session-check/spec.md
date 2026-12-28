## MODIFIED Requirements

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
