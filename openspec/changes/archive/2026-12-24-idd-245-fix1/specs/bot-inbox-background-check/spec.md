## MODIFIED Requirements

### Requirement: Each project has its own task

The name of the task SHALL come from the full path of the project as the system names it, as the name of the lock does, and SHALL not show the name of the folder. Two projects in folders with the same name SHALL have a task each, and `status` and `uninstall` SHALL speak of the task of the given project only.

The task SHALL check the folder to work in that its plist holds, whatever the environment of launchd says. The log and the notification SHALL name the folder of the project as the system does, not a link to it.

Older versions named the task after the folder. `inbox-install.sh` SHALL tell whose such a task is by the folder to work in that its plist holds, never by its name, and SHALL take a task for one of these only when it starts a script with the name `inbox-daemon.sh`:

| the plist names | what the script does with the task |
|---|---|
| this project, also through a link | `status` shows it and says to install again; `install` removes it, but only after launchd took the new one, and leaves no plist of the new one when launchd refuses; `uninstall` removes it |
| another project | leaves it, and when it has the name that this project had, says so with the folder |
| nothing that the script can read, no absolute path, or another program; or the plist is gone and launchd still has the task | when it has the name that this project had, leaves it, says that it cannot read whose it is, and prints the commands that remove it |
| a folder that does not exist | leaves it, says so with the folder, and prints the commands that remove it |

The script SHALL say that a task is removed only when launchd does not have it any more. When launchd keeps it, the script SHALL say so, leave the plist, print the command that shows the reason, and end with an error. What it says SHALL be the same in every locale.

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
- **THEN** the state says that a task is installed, names it and says to install again; the old task is the only one, with the only plist, while launchd refuses the new one, and is gone when the new one is there; the removal leaves no task

##### Example: task that is not touched

- **GIVEN** a task with the old name of this project whose plist names another project, is broken, is a list, holds a number or a relative path as the folder, or starts another program; or a task for this project that a person made, with a name of its own and another program
- **WHEN** a person asks for the state, installs the task, asks again and removes it, in the locale ISO 8859-1
- **THEN** the old task and its plist are as before, and the output says each time which task with the old name it left and why, and nothing about the one that a person made; the state counts the task of this project only

##### Example: task that launchd keeps

- **GIVEN** a task that an older version installed for this project, and a launchd that does not end any task
- **WHEN** a person removes it, installs the task twice and removes it again
- **THEN** each command says that launchd keeps the task and ends with an error, and no plist of a loaded task is deleted; when launchd ends tasks again, the next `install` leaves the new one only

##### Example: plist of the task is gone

- **GIVEN** a task with the old name of this project that launchd still has, and whose plist somebody deleted
- **WHEN** a person asks for the state, installs the task and removes it
- **THEN** the output names the old task each time and says that it left it, and the printed command removes it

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
- **WHEN** launchd starts the background check in a link to the folder, with a `CLAUDE_PROJECT_DIR` that names another one, and the check finds an item and shows a notification
- **THEN** the log and the notification name the folder itself, none of them is in an argument of any program that the script starts, `claude`, `curl`, `osascript` and `python3` included, and the session still gets the settings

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
