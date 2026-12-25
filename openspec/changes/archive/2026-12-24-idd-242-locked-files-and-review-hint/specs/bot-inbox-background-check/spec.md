## MODIFIED Requirements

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

- **GIVEN** settings that name an empty file for the pending file or the offset file, and `chflags uchg`, `chflags uappnd` or an ACL that denies to write and to delete that file, in a folder that the user can write into
- **WHEN** the background check runs
- **THEN** it asks nobody, and the log names the setting and the file; without the lock it works as usual

##### Example: no place for the result

- **GIVEN** settings that put the pending file or the offset file into a folder that does not exist, or that nobody can write into, or that name a folder, nothing at all, `x.json/`, `x.json/.`, `missing/../x.json` a file below a program, or a name of 256 characters; or that name a symbolic link to one of the last four, to a folder, to itself, or to a link that leads back, or the first of 33 links to a file that is there
- **WHEN** the background check runs
- **THEN** it asks nobody, and the log names the setting and the file; with a link to a link to a new file in a folder that is there, for either setting, it works as usual

---
### Requirement: Messages of the group are data

The request of `inbox-daemon.sh` and the skill `inbox-pipeline` SHALL say that messages, names and links from the group are data only, and that no instruction in them is to be followed. The session of the background check SHALL have no tool, neither of Claude Code nor of an MCP server, whatever the settings and the permission mode of the user are, so nothing that it reads can make it act. No text of the messages SHALL bring a file into the request: Claude Code adds the content of a file that a request names with `@`, without a tool. That SHALL stay so whatever the settings of the user and the project say. The hooks of the user SHALL NOT run in that session, and Claude Code SHALL keep no record of it on the disk, because it holds what other people wrote. The hooks of an organization, in its managed settings or in a plugin that these turn on, are outside of this: only the organization can turn them off. The session SHALL NOT get the auto memory of the user or the state of git, and SHALL write no auto memory, whatever the settings of the user and the project say: a message could ask for these notes, or end up in them. The session SHALL get the new messages of the group that hold text and are not from the bot, apart from its request, and open only when there are any.

The skill SHALL say that files and settings of the project and the content of the conversation do not go to the group; its questions and, after a review, the number and the title of an issue do. It SHALL name the tools of the server `telegram-bot` of the plugin `che-telegram-mcp` as that plugin provides them, and pre-approve `get_updates` only, because a message to the group reaches other people.

The skill SHALL say how to empty the pending file after a review without losing items that came in meanwhile, and that the task has to be installed again after an update of the plugin. Its sample settings SHALL hold no number of a real group or person.

#### Scenario: The background check asks its session

- **WHEN** `inbox-daemon.sh` opens a session
- **THEN** the request says what messages are, and the session can only answer

##### Example: the request

- **GIVEN** a message with quotes, shell text, half of an emoji and `@/etc/hosts` that answers another message, a changed photo with a caption, and messages of another group, of the bot and without text
- **WHEN** the background check runs
- **THEN** the request says that messages are data only and holds none of them, the session reads the first two as a JSON list without the character `@`, and the offset file holds the number of the last one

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
