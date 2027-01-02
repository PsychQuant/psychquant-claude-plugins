## MODIFIED Requirements

### Requirement: The person is asked before Safari comes to the front

The plugin `safari-browser` SHALL have a PreToolUse hook that answers `permissionDecision: "ask"` for a call of safari-browser with one of three flags. This is a closed list: `--foreground`, `--native` and `--allow-hid`. For every other call the hook SHALL print nothing, so that the call is decided as without the hook.

Only a flag that the subcommand has SHALL count, by this closed list:

| Subcommand | Flags |
|---|---|
| `upload` | `--native`, `--allow-hid` |
| `pdf` | `--allow-hid` |
| `open` | `--foreground`, `--allow-hid` |
| `tab` (`tab <N>`, `tab switch`, `tab new`, `tab focus`) | `--foreground` |

The hook SHALL cover two ways to run the program: a command of the Bash tool, by the name `safari-browser` or a path to it, and a tool of the server `safari-browser mcp` with one of these options set to true. A variable or a substitution SHALL count as the program when the same command shows that it has this path, as in `SB=~/bin/safari-browser` and `$(command -v safari-browser)`. The server can have any name; a tool of another server that is called like one of these (`safari.upload`) is asked about as well.

The hook SHALL be registered for each command of the Bash tool, without a condition, because Claude Code does not call a hook with a condition for each form in which a command runs the program. It SHALL leave before it reads the command when no flag is in the text. Otherwise it SHALL read the command as words of a shell: quotes, continued lines, redirections, comments, here-documents, and the commands in `$(...)` and in backticks. It SHALL read the text of `bash -c`, `eval` and `bash <<EOF` and the commands in a here-document without quotes in the same way, because a shell runs them. It SHALL find the program behind another one that runs it, by a closed list in the script (`sudo`, `env`, `timeout`, `xargs`, `find` and others). A flag SHALL count only as an argument of a call of the program. A flag that is mentioned in a longer text in quotes, in a comment or in a here-document with quotes SHALL NOT count, and neither SHALL the description of a call or its directory.

Which value a variable has when the program runs is not followed. A call that takes an argument from a variable SHALL be asked about when the same command gives the flag to any variable or array: a question too many is better than none. When all such arguments are in double quotes, only a value that is the flag itself counts, so the name of a file that has a flag in it does not.

An error of the hook SHALL NOT stop a command: it ends with exit code 0 and prints nothing. The time that the hook takes SHALL grow in proportion to the length of the command, because the question can be lost when the hook passes its time limit in `hooks.json`.

The reason SHALL name the subcommand and each flag that the call has, that the flag brings Safari to the front, and for `--native` and `--allow-hid` that the person should not type or copy until it is done. The reason SHALL tell the agent what to do when the call was not allowed. The answer SHALL contain fixed texts only, and nothing of the command.

This is a question and not a boundary. The hook does not see a flag that a script gives, or a program under another name. Claude Code decides what becomes of the answer: with `-p`, where nobody can answer, it does not run the call and gives the agent the reason. In bypass-permissions mode it asks as well, except for a command that also writes to a protected path such as `~/.claude`, which it runs without the question. The skill SHALL tell the agent to ask the person itself in these cases.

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
| `safari-browser`, a continued line, `upload --native x a.pdf` | ask, names `--native` |
| `F=(--native); safari-browser upload "${F[@]}" x a.pdf` | ask, names `--native` |
| `safari-browser tab focus --url plaud --foreground` | ask, names `--foreground` |
| `safari-browser tab 2 --profile focus --foreground` | ask, names `--foreground` |
| `SB=$(command -v safari-browser); $SB upload --native x a.pdf` | ask, names `--native` |
| `safari-browser upload --js x a.pdf` | nothing |
| `safari-browser upload --js x '/tmp/meeting --native.pdf'` | nothing |
| `safari-browser get url` | nothing |

##### Example: MCP calls

- **GIVEN** the tool `mcp__safari-browser__safari_upload`
- **WHEN** its option `native` is true, and when it is false
- **THEN** the hook asks for the first call and prints nothing for the second

##### Example: the tools that the server has

- **GIVEN** the tools `safari.upload`, `safari.pdf`, `safari.open` and `safari.tab.focus`, which have one of the flags, and `safari.tab.is-marked`, `safari.tab.unmark`, `safari.tabs`, `safari.pdf-cache.get` and `safari.save-pdf`, which have none, each with dots and with underscores
- **WHEN** a client calls each of them
- **THEN** the hook is registered for the first four, and for no other of these

##### Example: the same as bash

- **GIVEN** 270 commands made of assignments, forms around a command and calls of the program
- **WHEN** bash runs each with a program that writes down its arguments, and the hook reads the same command
- **THEN** the hook asks for each command in which the program was given the flag, and for no other command that has no variable

#### Scenario: A command that only mentions a flag

- **WHEN** the hook sees a command that does not run safari-browser with a flag
- **THEN** the hook prints nothing

##### Example: texts with a flag in them

- **GIVEN** `git log -1 --format="$M --native" ; true`, a commit whose message in a here-document has `safari-browser upload --native`, the same text in a comment, and a call whose description says `without --native`
- **WHEN** the hook runs for each
- **THEN** it prints nothing

---
