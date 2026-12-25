# bot-inbox-background-check Specification

## Purpose

The background check of the plugin `che-bot-toolkit`: `inbox-daemon.sh` reads the messages of a Telegram group, asks a session of Claude what they are about, and keeps what it proposes until a person reviews it.

## Requirements

### Requirement: Items wait until somebody reviews them

`inbox-daemon.sh` SHALL add new items behind those that already wait in the pending file, and SHALL then write the last `update_id` into the offset file, so that no message is read twice. When the pending file holds something that it cannot read, or the pending file or the offset file cannot be written, it SHALL ask neither Telegram nor a session, change no file but the log, name the file there and end with an error. An empty pending file SHALL count as no items. After it added items, only the owner SHALL be able to read the pending file.

#### Scenario: The background check finds items

- **WHEN** the answer holds items for a review
- **THEN** every item that nobody has reviewed is still in the pending file

##### Example: second check before the review

- **GIVEN** a check that finds one item, up to message 50
- **WHEN** a second check finds another item, up to message 60
- **THEN** the second check asked for the messages from 51, also when its answer names another number, the pending file holds both items in this order, the offset file holds 60, and only the owner can read the pending file

##### Example: items that cannot be read

- **GIVEN** a pending file with no JSON, a list, `items` that is no list, or no `items`
- **WHEN** the background check runs
- **THEN** it asks nobody, the file is as before, no offset file exists, and the log names the pending file; with an empty file it works as usual

##### Example: a file that is locked

- **GIVEN** settings that name an empty file for the pending file or the offset file, and `chflags uchg`, `chflags uappnd` or an ACL that denies to write and to delete that file, in a folder that the user can write into; or a pending file that is not there yet, in a folder that takes new files but lets none be replaced
- **WHEN** the background check runs
- **THEN** it asks nobody, and the log names the setting and the file; without the lock it works as usual

##### Example: no place for the result

- **GIVEN** settings that put the pending file or the offset file into a folder that does not exist, or that nobody can write into, or that name a folder, nothing at all, a name of 256 characters, `x.json/`, `x.json/.`, `missing/../x.json` or a file below a program; or that name a symbolic link to one of the last four, to a folder, to itself, or to a link that leads back, or the first of 33 links to a file that is there
- **WHEN** the background check runs
- **THEN** it asks nobody, and the log names the setting and the file; with a link to a link to a new file in a folder that is there, for either setting, it works as usual

---
### Requirement: Only a checked answer is used

`inbox-answer.py` SHALL take the last JSON object with a `status` from the answer, on one line or on several, with or without other text around it. It SHALL accept these fields only:

| field | accepted |
|---|---|
| `status` | `no_actionable_messages` or `pending_review` |
| `items` | with `pending_review`: a list that is not empty |
| `type` of an item | `new_issue` or `update_issue` |
| `issue_number` | `update_issue`: a whole number from 1; `new_issue`: absent |
| `title` | text on one line, not empty |
| `body` | text, not empty |
| `labels`, `source_messages` | absent, or a list of texts |
| `consensus` | absent, or a text |

`null` SHALL count as absent. Other fields SHALL NOT be written. When one value is not accepted, the whole answer SHALL be refused: no file changes except the log, which gives the reason, and the script ends with an error. The next check then reads the same messages.

#### Scenario: The session of the background check answers

- **WHEN** the session ends
- **THEN** its answer is used as a whole or not at all

##### Example: answers that are refused

- **GIVEN** the offset 41 and an answer without JSON, with half of an object, with another status, without items, with items that are no objects, or with a good item before one that lacks a field or has a wrong value, such as a title with a line break in it or at its end
- **WHEN** the background check runs
- **THEN** no pending file exists, the offset is still 41, and the log says that the answer cannot be used

##### Example: answers that are used

- **GIVEN** a good answer with unknown fields and with `null` values, on one line, on several lines, in a code block between sentences with braces, or after another object
- **WHEN** the background check runs
- **THEN** the pending file holds the same items each time, with the known fields only

---
### Requirement: Every successful check leaves its time

The hook takes the time of the offset file as the time of the last check. `inbox-daemon.sh` SHALL therefore write that file after every check that ends well: the last `update_id` that Telegram gave, or the number from before when it gave none. The skill `inbox-pipeline` SHALL say to write it also when there are no new messages.

#### Scenario: The background check finds nothing to do

- **WHEN** Telegram has no new message of the group, or the answer has no items
- **THEN** the hook no longer says that the last check was long ago

##### Example: time of the last check

| before | from Telegram | offset file after |
|---|---|---|
| no file | nothing | 0 |
| 41, 2.5 hours old | nothing | 41 |
| 41, 2.5 hours old | message 45 of another group | 45 |
| 41, 2.5 hours old | message 50, and the answer is `no_actionable_messages` | 50 |

Each time, the hook prints nothing after the check.

---
### Requirement: The script gets the messages

`inbox-daemon.sh` SHALL ask the Bot API of Telegram for the new messages itself, at most 100 at a time, with the token that the plugin `che-telegram-mcp` keeps in the Keychain. The token SHALL be in no argument of a program, in no request to a session, and not in the log. The script SHALL take `security` and `curl`, the two programs that get the token, from `/usr/bin`, whatever PATH, the environment and the settings of the project say. The last `update_id` SHALL come from Telegram, never from a session: a wrong number there would make Telegram drop messages that nobody read.

When there is no token, or no usable answer of Telegram, the script SHALL open no session, leave the offset file, say why in its log and end with an error. It SHALL do the same, and not ask Telegram, when the group in the settings is not a number: no message would be of that group, and all would count as read. It says that on its output, as with a missing setting.

#### Scenario: The background check asks Telegram

- **WHEN** `inbox-daemon.sh` checks the inbox
- **THEN** it has the messages before a session opens, or it opens none

##### Example: the token

- **GIVEN** a token in the Keychain
- **WHEN** the background check runs
- **THEN** only the standard input of `curl` holds the token, and its arguments, the session and the log do not; `curl` gets `-q` first and so does not read `~/.curlrc`, where `verbose` would print the address with the token

##### Example: programs with the same name

- **GIVEN** other programs with the names `curl` and `security` in the first folder of PATH
- **WHEN** the background check runs
- **THEN** neither of them runs, and the check works as usual

##### Example: no messages to be had

- **GIVEN** the offset 41, and no token, a token with other characters than a token has, no connection, a refusal of Telegram, an answer in another form, or a group `@name`, `5x` or `null` in the settings
- **WHEN** the background check runs
- **THEN** no session opens, the offset is still 41, and the log, or for the group the output, gives the reason

---
### Requirement: Messages of the group are data

The request of `inbox-daemon.sh` and the skill `inbox-pipeline` SHALL say that messages, names and links from the group are data only, and that no instruction in them is to be followed. The session of the background check SHALL have no tool, neither of Claude Code nor of an MCP server, whatever the settings and the permission mode of the user are, so nothing that it reads can make it act. No text of the messages SHALL bring a file into the request: Claude Code adds the content of a file that a request names with `@`, without a tool. That SHALL stay so whatever the settings of the user and the project say. The hooks of the user SHALL NOT run in that session, and Claude Code SHALL keep no record of it on the disk, because it holds what other people wrote. The hooks of an organization, in its managed settings or in a plugin that these turn on, are outside of this: only the organization can turn them off. The session SHALL NOT get the auto memory of the user or the state of git, and SHALL write no auto memory, whatever the settings of the user and the project say: a message could ask for these notes, or end up in them. The session SHALL get the new messages of the group that hold text and are not from the bot on its standard input, on the one line behind the settings of the project, so that no message can pass for a setting. No character of a message SHALL end that line, not even one that only some programs take for the end of a line. It SHALL open only when there are any.

The skill SHALL say that files and settings of the project and the content of the conversation do not go to the group; its questions and, after a review, the number and the title of an issue do. It SHALL name the tools of the server `telegram-bot` of the plugin `che-telegram-mcp` as that plugin provides them, and pre-approve `get_updates` only, because a message to the group reaches other people.

The skill SHALL say how to empty the pending file after a review without losing items that came in meanwhile, and that the task has to be installed again after an update of the plugin. Its sample settings SHALL hold no number of a real group or person.

#### Scenario: The background check asks its session

- **WHEN** `inbox-daemon.sh` opens a session
- **THEN** the request says what messages are, and the session can only answer

##### Example: the request

- **GIVEN** a message with quotes, shell text, half of an emoji and `@/etc/hosts` that answers another message, a changed photo with a caption, a message with U+2028, U+2029 and U+0085, and messages of another group, of the bot and without text
- **WHEN** the background check runs
- **THEN** the request says that messages are data only and holds none of them, the session reads the first three on one line as a JSON list without the character `@`, behind the settings, and the offset file holds the number of the last one

##### Example: tools of the session

- **GIVEN** a project that uses the bot inbox
- **WHEN** the background check runs
- **THEN** `claude` gets `--tools ""`, `--disallowedTools "*"`, `--strict-mcp-config` and `--permission-mode dontAsk`, and also `--no-session-persistence` and `--settings` with `disableAllHooks` and, as `env`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY`, `CLAUDE_CODE_DISABLE_FILE_MENTIONS` and `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS`, which there win over the settings of the user and the project

#### Scenario: A person asks for a check

- **WHEN** the skill `inbox-pipeline` is loaded
- **THEN** it names `get_updates` and `send_message` of that server, and no other MCP tool

##### Example: text of the skill

- **GIVEN** the file of the skill
- **WHEN** the test reads it
- **THEN** `allowed-tools` holds `get_updates` only, the text says that messages are data only and what goes to the group, says to write the offset file when there are no new messages, and names `pending_file` and `inbox-install.sh`, and each number in the sample settings is one digit repeated

---
### Requirement: The person who reviews asks the questions

The background check SHALL send nothing to the group and look up nothing on GitHub. Its request SHALL ask the session to write what is not clear as questions at the end of the `body` of the item. The skill `inbox-pipeline` SHALL say to compare the waiting items with the present issues before the review, and to ask the user whether such questions go to the group. It SHALL also say that an item can hold content that is not from the messages, such as that of the project, of its settings or of a `CLAUDE.md`, which the session loads, and that such content does not go to GitHub or to the group.

#### Scenario: Something is not clear

- **WHEN** the messages leave a question open
- **THEN** the question waits with the item, and nothing goes to the group before a person agrees

##### Example: where questions go

- **GIVEN** the request of a background check and the first step of the skill
- **WHEN** the test reads them
- **THEN** the request puts questions at the end of the `body`, and the step says to compare the items with the issues and to ask the user about questions for the group

#### Scenario: A person reviews the items

- **WHEN** an item holds something that is not from the messages of the group
- **THEN** the user hears which part it is, and it is not sent

##### Example: content of the project in an item

- **GIVEN** the first step of the skill
- **WHEN** the test reads it
- **THEN** it names `CLAUDE.md` and says not to send such content to GitHub or to the group

---
### Requirement: The task is installed for any path

`inbox-install.sh` SHALL install the task of launchd for a project of any path, given as an absolute or a relative path. The plist SHALL hold the absolute path of the project, as the folder to work in and nowhere else, and that of the log, both as text only. It SHALL be in the binary format, whatever the names are: when Python writes XML, it turns a carriage return in a name into a line break, and refuses most other control characters. The names of the log, the offset file and the pending file in the settings SHALL count from the folder of the project when they are relative, and as they are when they are absolute. Each command that the script prints SHALL do the same when it is pasted into a shell, from any directory and in any locale.

The PATH in the plist SHALL start with the folder of the `claude` that the script finds, because launchd does not read the settings of a shell. When it finds none, the script SHALL say so and install nothing. It SHALL do the same when it cannot open the log to write, or when the log is a pipe, which waits for a reader: nobody would read why a check failed. `status` SHALL say when the log is a folder.

#### Scenario: A person installs the background check

- **WHEN** a person runs `inbox-install.sh <project> install`
- **THEN** launchd gets a plist that it can read, and the printed commands work

##### Example: the plist

- **GIVEN** a home directory without `Library/LaunchAgents`, a project whose name holds `&`, `<`, spaces, quotes, `;`, `$(…)` and a Chinese character, and a log name that holds the tags of another key, or a log with an absolute path outside the project
- **WHEN** the task is installed, in the locales `C`, ISO 8859-1 and Big5
- **THEN** the plist is in the binary format and holds exactly the eight keys of the task and the environment, with the paths and the log name as they are

##### Example: names that XML cannot hold

- **GIVEN** a project folder, a log and a folder of `claude` whose names each hold a carriage return, a carriage return before a line break, or other control characters; and a project with a usual name, where only the other two hold a carriage return
- **WHEN** the task is installed, its state is asked for, and it is removed
- **THEN** the plist that launchd gets has the three names as they are, the state says that the task is installed, and nothing is left

##### Example: place of claude

- **GIVEN** a `claude` in a folder with a space in its name, which PATH names with a relative path, and a PATH without any
- **WHEN** a person installs the task
- **THEN** the PATH in the plist finds that `claude` from every directory; without any, there is no plist and no task, and the output says why

##### Example: no place for the log

- **GIVEN** settings with a log that is a folder, given as a relative or an absolute path, that is a pipe, that is empty, or that is in a folder that does not exist
- **WHEN** a person installs the task
- **THEN** there is no plist and no task, and the output names `log_file`. With a good log, only the owner can read the new file, and when a folder takes its place later, `status` says so

##### Example: the printed commands

- **GIVEN** the same project
- **WHEN** each printed command runs in a shell from another directory: the check by hand, the state, then the removal
- **THEN** the check writes the offset file of the project, the state says that the task is installed, the removal ends it and deletes the plist, and no part of the name runs

##### Example: relative path

- **GIVEN** a path of the project with `..` in it
- **WHEN** the task is installed
- **THEN** the plist holds the absolute path

---
### Requirement: The state names an old script

The plist holds the path of the script in the version of the plugin that installed the task. `inbox-install.sh` SHALL say after an installation that it has to run again after an update of the plugin. `status` SHALL say so when the plist names another script than the one of its own version, or cannot be read.

#### Scenario: The plugin is updated

- **WHEN** a person asks for the state after an update
- **THEN** the output says that the task has to be installed again

##### Example: state of the task

- **GIVEN** a task of another project whose name starts the same
- **WHEN** a person asks for the state, installs the task, asks again, and asks once more with the plist of another version and with a plist that cannot be read
- **THEN** the state is first not installed, then installed without a remark, and in the last two cases it says to install again; with absolute paths for the offset file, the pending file and the log, it shows what they hold

---
### Requirement: The log stays short

`inbox-daemon.sh` SHALL keep the last 200 lines of its log when it starts, also for a check that fails, for settings without a group or a repository, and for `--dry-run`. It SHALL write them into the same file, because launchd holds that file open for what the script prints. Only the owner SHALL be able to read the log, as with the pending file: it holds the answers that were refused, and with them text of the group. When the setting of the log names a folder, the script SHALL say so on its output, ask nobody and change nothing. A log that is no ordinary file, such as `/dev/null`, SHALL keep its permissions.

#### Scenario: The log grows

- **WHEN** a check starts
- **THEN** the older lines are gone, and what comes later is still in the log

##### Example: long log

- **GIVEN** a log of 300 lines that everybody can read and another program holds open, and a check that fails
- **WHEN** the check ran and the other program writes a line
- **THEN** the log starts with line 101, holds the answer that was refused and then the line of the other program, and only the owner can read it; with settings that name no group, a log of 300 lines has 200 after the check

##### Example: settings that name no file for the log

- **GIVEN** settings with the log `/dev/null`, a pipe of the user that everybody can read, `logs`, which is a folder, or `.`
- **WHEN** the background check runs
- **THEN** with `/dev/null` and with the pipe it works as usual, and the permissions of the pipe are as before; with a folder it asks nobody, says that the log is a folder, and the permissions of the folder are as before

---
### Requirement: One check of a project at a time

While `inbox-daemon.sh` checks a project, a second start for the same project SHALL ask nobody, change no file but the log, say so there and end with status 0. The project SHALL count as the same by its full path as the system names it, however a person writes it, and not by the name of its folder. A check that ended in any way SHALL not stop a later one, also when one of its programs that waits for an answer still runs: `security`, `curl`, `claude`, or the one that shows the notification. Its other programs end by themselves at once.

The file that marks a running check SHALL be in `~/Library/Application Support/bot-inbox/`, a folder that only the user can read and write, and SHALL hold nothing. When the script cannot make it, it SHALL ask nobody and end with an error. A file that an older version left in `/tmp` SHALL have no effect, and the script SHALL not delete it: other accounts can write there.

#### Scenario: Two checks start

- **WHEN** a check starts while another one runs
- **THEN** it waits for its next turn only when both are for the same project

##### Example: one check of a project at a time

- **GIVEN** a check whose session has not answered yet
- **WHEN** a second check starts with the path of the same project, with a symbolic link to it or with the path in other letter case, and one for another project with the same name
- **THEN** the second check asks nobody, writes no offset file and says in the log that another one runs, and the other project is checked. After the first check ended, the next one works as usual

##### Example: a check that is killed

- **GIVEN** a check that is killed, alone, while `security`, `curl`, `claude` or the program that shows the notification has not answered yet
- **WHEN** the next check starts while that program still runs
- **THEN** it works as usual

##### Example: place of the lock

- **GIVEN** a home folder without `Library`, or one whose `Library/Application Support/bot-inbox` other accounts can open
- **WHEN** the background check runs
- **THEN** `Library/Application Support/bot-inbox` holds one empty file whose name does not show the project, only the user can open the folder, and the script does not name `/tmp`; when the home folder cannot hold the file, the script asks nobody and ends with status 1

---
### Requirement: Each project has its own task

The name of the task SHALL come from the full path of the project as the system names it, as the name of the lock does, and SHALL not show the name of the folder. Two projects in folders with the same name SHALL have a task each, and `status` and `uninstall` SHALL speak of the task of the given project only.

The task SHALL check the folder to work in that its plist holds, whatever the environment of launchd says. The plist, the log and the notification SHALL name the folder of the project as the system does: not a link to it, which can lead to another project later, and not in the letter case that a person typed.

Older versions named the task after the folder. `inbox-install.sh` SHALL tell whose such a task is by the folder to work in that its plist holds, never by its name, and SHALL take a task for one of these only when it starts a script with the name `inbox-daemon.sh` and its label is the name of its plist. The old name of a project is the one for the path that the person gives, because an older version named the task after a link too:

| the plist names | what the script does with the task |
|---|---|
| this project, also through a link | `status` shows it and says to install again; `install` removes it, but only after launchd took the new one, and leaves no plist of the new one when launchd refuses; `uninstall` removes it |
| another project | leaves it, and when it has the name that this project had, says so with the folder |
| nothing that the script can read, no absolute path, a folder with a NUL in it, or another program; or the plist is gone and launchd still has the task | when it has the name that this project had, leaves it, says that it cannot read whose it is, and prints the commands that remove it. When the plist is gone and another plist gives a task this name, says which plist it is and that the task may be the one of that plist, and prints no command |
| anything, but gives the task a label that is not the name of the plist | when the plist has the name that this project had, leaves it, says which label it gives, and prints the commands that remove the task with that label and the plist. When launchd has a task with the name of the plist, because the label was changed after it took the plist, the command names that task, and the one with the label only when launchd has it too |
| a folder that does not exist | leaves it, says so with the folder, and prints the commands that remove it |

A plist whose label is its own name owns the task with that name, also when there is a copy of it under another name. In every other case no command that the script prints SHALL remove the present task of this project, a task whose label another plist gives, or one whose name another plist has. When launchd has the task that the plist names and the printed commands leave it, the script SHALL say so. A disk of macOS finds a file also in other letter case and in another Unicode form; a plist that the script finds in this way is the plist itself, not another one.

launchd knows a task by its label, not by the name of the plist. No command that the script prints SHALL name a label that is empty or holds a slash, because `launchctl` would take it for something else than this task; for such a plist the script SHALL say that it cannot read whose it is.

When the script cannot read the plists to the end, it SHALL say so, do nothing, and end with an error. It SHALL NOT open what is no regular file.

The script SHALL say that a task is removed only when launchd does not have it any more. When launchd keeps it, the script SHALL say so, leave the plist, print the command that shows the reason, and end with an error. What it says SHALL be the same in every locale.

A name in the output, of a task, a folder or a file, SHALL be on one line: each control character and line break in it is printed as a space. The commands keep the name as it is, in a form that a shell reads as that name. What `launchctl list` prints about a task is passed on as it is.

#### Scenario: Two projects have the same name

- **WHEN** a person installs the background check for both
- **THEN** both are checked

##### Example: each has its task

- **GIVEN** two projects in folders with the same name, and one whose name has 255 bytes
- **WHEN** a person installs the task for all three, installs the first again through a symbolic link and with its path in other letter case, and then removes it
- **THEN** there are three tasks, each for its own project and with its folder, not the link, until the first is removed; `status` says that it is not installed, and that the second still is

#### Scenario: A task has an old name

- **WHEN** a person runs `inbox-install.sh` for a project after an update of the plugin
- **THEN** an old task whose plist names this project is replaced, so that one is left, and no project loses its task to another

##### Example: task of this project

- **GIVEN** a task that an older version installed for this project, or for a symbolic link to it
- **WHEN** a person asks for the state, installs the task while launchd refuses it, installs it again, and removes it; and, from the start, removes it at once
- **THEN** the state says that a task is installed, names it and says to install again; the old task is the only one, with the only plist, while launchd refuses the new one, and is gone when the new one is there; the removal leaves no task

##### Example: task that is not touched

- **GIVEN** a task with the old name of this project whose plist names another project, is broken, is a list, holds a number or a relative path as the folder, starts another program, or has a label that is empty, holds a slash or is a number; or a task for this project that a person made, with a name of its own and another program
- **WHEN** a person asks for the state, installs the task, asks again and removes it, in the locale ISO 8859-1
- **THEN** the old task and its plist are as before, and the output says each time which task with the old name it left and why, with commands that name this task only, and nothing about the one that a person made; the state counts the task of this project only

##### Example: another label in the plist

- **GIVEN** a plist with the old name of this project whose label is another one: one that nothing else has and that holds spaces, `$(…)` and a Chinese character, that of the task of another project, or that of the present task of this project
- **WHEN** a person asks for the state, removes the task, installs it and asks again, in the locale ISO 8859-1, and then runs the printed commands
- **THEN** the output names the plist and the label each time and the plist is as before; after the commands the plist and the task with the first label are gone, and the tasks of both projects are still there

##### Example: task that launchd keeps

- **GIVEN** a task that an older version installed for this project, and a launchd that does not end any task
- **WHEN** a person removes it, installs the task twice and removes it again
- **THEN** each command says that launchd keeps the task and ends with an error, and no plist of a loaded task is deleted; when launchd ends tasks again, the next `install` leaves the new one only

##### Example: plist of the task is gone

- **GIVEN** a task with the old name of this project, or named after a symbolic link to it, that launchd still has, and whose plist somebody deleted
- **WHEN** a person asks for the state, installs the task and removes it, with the path of the project or that of the link
- **THEN** the output names the old task each time and says that it left it, and the printed command removes it

##### Example: folder of the project is gone

- **GIVEN** a task under a present name and one under an old name, both for folders that do not exist any more, one of them with an apostrophe in its name
- **WHEN** a person asks for the state of another project and installs it
- **THEN** both tasks are still there, the output names them and their folders, and the printed commands remove these two only

##### Example: a folder with a NUL

- **GIVEN** a binary plist with the old name of this project, or with a name of its own, whose folder holds a NUL, and after it text that names the task of another project
- **WHEN** a person asks for the state, installs the task and removes it
- **THEN** the output says each time that it cannot read whose the old task is, with commands that name this task only, and nothing about the one with a name of its own; all tasks but the present one are as before

##### Example: a label that finds its own plist

- **GIVEN** a plist with the old name of a project whose label differs only in letter case, or only in the Unicode form of `é`, and launchd with the task of that label
- **WHEN** a person asks for the state and runs the printed commands
- **THEN** they name that label and the plist, and both are gone

##### Example: a label that was changed later

- **GIVEN** a task with the old name of this project that launchd has, and whose plist somebody then gave another label: a new one, that of the task of another project, or that of the present task of this project
- **WHEN** a person asks for the state, installs the task and asks again, and then runs the printed commands
- **THEN** they name the task that launchd has and the plist, and the task with the new label too when launchd has both; these are gone, and the tasks of both projects are still there

##### Example: two plists with the labels of each other

- **GIVEN** a plist with the old name of this project and another plist, each with the name of the other one as its label, and launchd with both tasks
- **WHEN** a person asks for the state, runs the printed command, and then asks again, installs the task and removes it
- **THEN** the only printed command deletes the first plist, and the output says that the task stays; after it no command is printed, the output names the plist that gives a task this name, and both tasks are still there

##### Example: a plist that cannot be read, and another with its name

- **GIVEN** a broken plist with the old name of this project, and another plist that gives its task this name, with and without the task in launchd
- **WHEN** a person asks for the state
- **THEN** the only printed command deletes the broken plist, and the output says that the task stays only when launchd has it

##### Example: a copy of the plist

- **GIVEN** a plist with the old name of this project that cannot be read as one of ours, or one for a folder that is gone, and a copy of it with another name
- **WHEN** a person asks for the state and runs the printed commands
- **THEN** the task and its plist are gone, and the copy is still there

##### Example: the tasks cannot be read to the end

- **GIVEN** a task with the old name of this project, a pipe whose name ends with `.plist`, and then a `python3` that fails
- **WHEN** a person asks for the state, and with the failing `python3` asks for the state, installs the task and removes it
- **THEN** the pipe does not stop the script; with the failing `python3` each command says that it could not read the tasks, ends with an error, and changes nothing

##### Example: names with line breaks

- **GIVEN** a label, a folder of another project, a folder that is gone, the project itself and its log, whose names hold a line break and after it text that looks like a command of the script, and other control characters
- **WHEN** a person asks for the state, installs the task and removes it
- **THEN** no control character other than the line breaks of the script is in the output, a space is in the place of each, and the only commands in it are those of the script

---
### Requirement: Other accounts do not see the settings

Every account of a Mac can list the arguments of all programs. `inbox-daemon.sh` SHALL therefore put the number of the group, the name of the repository, the number of the bot, the names and numbers of the members and the path of the project into no argument of a program that it starts, and the task of launchd SHALL start it without the path. They go through an input or the folder to work in.

Two things are outside of this: a path that a person types into a command, and the names of files in the settings, which programs such as `touch` and `chmod` take as arguments only.

#### Scenario: A program of the background check runs

- **WHEN** another account lists the programs during a check
- **THEN** it does not learn which project, group or people the check is for

##### Example: arguments of the programs

- **GIVEN** a project with a group, a repository, a bot, a member and a folder name that nothing else holds, and a new message
- **WHEN** launchd starts the background check in a link to the folder, with a `CLAUDE_PROJECT_DIR` that names another one, and the check finds an item and shows a notification
- **THEN** the log and the notification name the folder itself, none of them is in an argument of any program that the script starts, `claude`, `curl`, `osascript` and `python3` included, and the session still gets the settings

---
