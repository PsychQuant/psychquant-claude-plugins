## Purpose

When the plugin `safari-browser` asks the person before a command takes the screen or the keyboard, and what its skills say about such commands.

## ADDED Requirements

### Requirement: The person is asked before Safari comes to the front

The plugin `safari-browser` SHALL have a PreToolUse hook that answers `permissionDecision: "ask"` for a call of safari-browser with one of three flags. This is a closed list: `--foreground`, `--native` and `--allow-hid`. For every other call the hook SHALL print nothing, so that the call is decided as without the hook.

The hook SHALL cover two ways to run the program: a command of the Bash tool that has `safari-browser` or a path to it, and a tool of the server `safari-browser mcp` with one of these options set to true, under any name of the server. The three flags belong to four subcommands, `upload`, `pdf`, `open` and `tab`, and only these count.

Claude Code runs a hook without its condition for a command that it cannot take apart. So the hook SHALL look for the program and the subcommand in the command itself. A name that follows a backtick SHALL NOT count, because it is prose in the message of a commit. The description of a call, its directory and the texts among the arguments of an MCP call SHALL NOT count either.

The reason SHALL name each flag that the call has and what it does to the screen and the keyboard. It SHALL tell the agent what to do when the call was not allowed. The answer SHALL contain fixed texts only, and nothing of the command.

This is a question and not a boundary: a flag that a script gives, or a program under another name, is not seen.

#### Scenario: A command with one of the flags

- **WHEN** an agent runs a command of safari-browser with one of the three flags
- **THEN** the hook answers `ask`, with a reason that names the flag

##### Example: Bash commands

| Command | Answer |
|---|---|
| `safari-browser upload --native "input[type=file]" a.pdf` | ask, names `--native` |
| `cd /tmp && safari-browser pdf --allow-hid out.pdf` | ask, names `--allow-hid` |
| `~/bin/safari-browser open https://example.org --foreground` | ask, names `--foreground` |
| `safari-browser --pacing cauchy upload --native x a.pdf` | ask, names `--native` |
| `safari-browser upload --js x a.pdf` | nothing |
| `safari-browser get url` | nothing |

##### Example: MCP calls

- **GIVEN** the tool `mcp__safari-browser__safari_upload`
- **WHEN** its option `native` is true, and when it is false
- **THEN** the hook asks for the first call and prints nothing for the second

#### Scenario: A command that only mentions a flag

- **WHEN** Claude Code runs the hook for a command that does not run safari-browser with a flag
- **THEN** the hook prints nothing

##### Example: texts with a flag in them

- **GIVEN** `git log -1 --format="$M --native" ; true`, a commit whose message has `safari-browser upload --native` in backticks, and a call whose description says `without --native`
- **WHEN** the hook runs for each
- **THEN** it prints nothing

### Requirement: The skills prefer a way that stays behind the person

The main skill of the plugin SHALL say that a way without these flags comes first, that the agent says why a flag is needed before it uses one, and that it does not try a call that was not allowed in another form. `safari-plaud-upload` SHALL attach a file of up to 10 MB without a file dialog, and use the dialog only for a larger file or when the page does not take the file.

#### Scenario: Attaching a file

- **WHEN** an agent follows `safari-plaud-upload` with a file of at most 10 MB
- **THEN** the first command that it is given is `upload --js`

##### Example: the order of the two commands

- **GIVEN** the text of `safari-plaud-upload`
- **WHEN** it is read from the start
- **THEN** `safari-browser upload --js` comes before `safari-browser upload --native`
