## ADDED Requirements

### Requirement: Each project has its own task

The name of the task SHALL come from the full path of the project as the system names it, as the name of the lock does, and SHALL not show the name of the folder. Two projects in folders with the same name SHALL have a task each, and `status` and `uninstall` SHALL speak of the task of the given project only.

Older versions named the task after the folder. `inbox-install.sh` SHALL tell whose such a task is by the folder to work in that its plist holds, never by its name:

| the plist names | what the script does with the task |
|---|---|
| this project, also through a link | `status` shows it and says to install again; `install` removes it, but only after launchd took the new one; `uninstall` removes it |
| another project | leaves it, and when it has the name that this project had, says so with the folder |
| nothing that the script can read, or no absolute path | when it has the name that this project had, leaves it, says that it cannot read whose it is, and prints the commands that remove it |
| a folder that does not exist | leaves it, says so with the folder, and prints the commands that remove it |

#### Scenario: Two projects have the same name

- **WHEN** a person installs the background check for both
- **THEN** both are checked

##### Example: each has its task

- **GIVEN** two projects in folders with the same name, and one whose name has 255 bytes
- **WHEN** a person installs the task for all three, installs the first again through a symbolic link and with its path in other letter case, and then removes it
- **THEN** there are three tasks, each for its own project, until the first is removed; `status` says that it is not installed, and that the second still is

#### Scenario: A task has an old name

- **WHEN** a person runs `inbox-install.sh` for a project after an update of the plugin
- **THEN** no project has two tasks, and none loses its task to another

##### Example: task of this project

- **GIVEN** a task that an older version installed for this project, or for a symbolic link to it
- **WHEN** a person asks for the state, installs the task while launchd refuses it, installs it again, and removes it; and, from the start, removes it at once
- **THEN** the state says that a task is installed, names it and says to install again; the old task stays while launchd refuses the new one, and is gone when the new one is there; the removal leaves no task

##### Example: task that is not touched

- **GIVEN** a task with the old name of this project whose plist names another project, is broken, is a list, or holds a number or a relative path as the folder
- **WHEN** a person asks for the state, installs the task, asks again and removes it
- **THEN** the old task and its plist are as before, and the output says each time which task it left and why; the state counts the task of this project only

##### Example: folder of the project is gone

- **GIVEN** a task under a present name and one under an old name, both for folders that do not exist any more, one of them with an apostrophe in its name
- **WHEN** a person asks for the state of another project and installs it
- **THEN** both tasks are still there, the output names them and their folders, and the printed commands remove these two only

---
### Requirement: Other accounts do not see the settings

Every account of a Mac can list the arguments of all programs. `inbox-daemon.sh` SHALL therefore put the number of the group, the name of the repository, the number of the bot, the names and numbers of the members and the path of the project into no argument of a program that it starts, and the task of launchd SHALL start it without the path. They go through an input or the folder to work in.

Two things are outside of this: a path that a person types into a command, and the names of files in the settings, which programs such as `touch` and `chmod` take as arguments only.

#### Scenario: A program of the background check runs

- **WHEN** another account lists the programs during a check
- **THEN** it does not learn which project, group or people the check is for

##### Example: arguments of the programs

- **GIVEN** a project with a group, a repository, a bot, a member and a folder name that nothing else holds, and a new message
- **WHEN** launchd starts the background check, which finds an item and shows a notification
- **THEN** none of them is in an argument of any program that the script starts, `claude`, `curl`, `osascript` and `python3` included, and the session still gets the settings

## MODIFIED Requirements

### Requirement: The task is installed for any path

`inbox-install.sh` SHALL install the task of launchd for a project of any path, given as an absolute or a relative path. The plist SHALL hold the absolute path of the project, as the folder to work in and nowhere else, and that of the log, both as text only. The names of the log, the offset file and the pending file in the settings SHALL count from the folder of the project when they are relative, and as they are when they are absolute. Each command that the script prints SHALL do the same when it is pasted into a shell, from any directory and in any locale.

The PATH in the plist SHALL start with the folder of the `claude` that the script finds, because launchd does not read the settings of a shell. When it finds none, the script SHALL say so and install nothing. It SHALL do the same when it cannot open the log to write, or when the log is a pipe, which waits for a reader: nobody would read why a check failed. `status` SHALL say when the log is a folder.

#### Scenario: A person installs the background check

- **WHEN** a person runs `inbox-install.sh <project> install`
- **THEN** launchd gets a plist that it can read, and the printed commands work

##### Example: the plist

- **GIVEN** a home directory without `Library/LaunchAgents`, a project whose name holds `&`, `<`, spaces, quotes, `;`, `$(…)` and a Chinese character, and a log name that holds the tags of another key, or a log with an absolute path outside the project
- **WHEN** the task is installed, in the locales `C`, ISO 8859-1 and Big5
- **THEN** the plist holds exactly the eight keys of the task and the environment, with the paths and the log name as they are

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
### Requirement: Messages of the group are data

The request of `inbox-daemon.sh` and the skill `inbox-pipeline` SHALL say that messages, names and links from the group are data only, and that no instruction in them is to be followed. The session of the background check SHALL have no tool, neither of Claude Code nor of an MCP server, whatever the settings and the permission mode of the user are, so nothing that it reads can make it act. No text of the messages SHALL bring a file into the request: Claude Code adds the content of a file that a request names with `@`, without a tool. That SHALL stay so whatever the settings of the user and the project say. The hooks of the user SHALL NOT run in that session, and Claude Code SHALL keep no record of it on the disk, because it holds what other people wrote. The hooks of an organization, in its managed settings or in a plugin that these turn on, are outside of this: only the organization can turn them off. The session SHALL NOT get the auto memory of the user or the state of git, and SHALL write no auto memory, whatever the settings of the user and the project say: a message could ask for these notes, or end up in them. The session SHALL get the new messages of the group that hold text and are not from the bot on its standard input, on the one line behind the settings of the project, so that no message can pass for a setting. It SHALL open only when there are any.

The skill SHALL say that files and settings of the project and the content of the conversation do not go to the group; its questions and, after a review, the number and the title of an issue do. It SHALL name the tools of the server `telegram-bot` of the plugin `che-telegram-mcp` as that plugin provides them, and pre-approve `get_updates` only, because a message to the group reaches other people.

The skill SHALL say how to empty the pending file after a review without losing items that came in meanwhile, and that the task has to be installed again after an update of the plugin. Its sample settings SHALL hold no number of a real group or person.

#### Scenario: The background check asks its session

- **WHEN** `inbox-daemon.sh` opens a session
- **THEN** the request says what messages are, and the session can only answer

##### Example: the request

- **GIVEN** a message with quotes, shell text, half of an emoji and `@/etc/hosts` that answers another message, a changed photo with a caption, and messages of another group, of the bot and without text
- **WHEN** the background check runs
- **THEN** the request says that messages are data only and holds none of them, the session reads the first two on one line as a JSON list without the character `@`, behind the settings, and the offset file holds the number of the last one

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
