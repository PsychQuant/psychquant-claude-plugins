# skill-bash-preapproval Specification

## Purpose

The skills and commands of the plugins let Claude run some Bash commands without asking the user. This spec says which ones, how a new rule is reviewed, and that rules for the tools that write files are reviewed in the same way.

## Requirements

### Requirement: Pre-approved Bash commands are reviewed

A Bash rule in `allowed-tools` lets Claude run a command without asking the user. Every Bash rule in the front matter of a Markdown file under `plugins/` SHALL be in the reviewed list of `tests/repo/test_allowed_tools.py`, which gives the reason for each rule, and the test SHALL fail for any other rule. A rule SHALL NOT be added to the list when an argument of its command can run another program, or write a file to a place of the caller's choice. The same goes for a program of the plugin itself.

The skills and commands SHALL pre-approve these Bash commands. Before any other command, Claude Code asks the user, or, for a command that it knows as read-only, runs it.

| plugin | pre-approved |
|---|---|
| batch-ocr | nothing: its script runs `bestocr`, which can start other programs, for any folder that the arguments name |
| che-apple-dev | the list of devices (`device-manage`, `build-deploy`); the list of teams and of signing identities (`apple-oauth-setup`); nothing in the other two |
| che-creative-suite | `mkdir`, `ls` |
| che-dropbox-ignore | its program `dropbox-ignore`, which takes one path and only marks build output there for Dropbox |
| claude-switch | `echo`, `ls`, `cat`, `grep`, `wc`, `mkdir`, as each command needs them |
| gifthub | `~/bin/gfh version` in `gfh-status`; nothing in `gfh-import` |
| mcp-tcc | in both skills `ls`, `grep`, `otool -s`; in `tcc-diagnose` also `pgrep`, `ps`, `sw_vers`, `/usr/bin/log show` and its script `responsible-process.swift`, which takes process numbers and only reads; in `tcc-instrument` also `plutil -p`. Not `codesign -d` and `sqlite3 -readonly -safe`: both can write a file, and the second can run a program |
| safari-browser | in the main skill, every subcommand except `js`, `exec`, `screenshot`, `save-image`, `save-pdf`, `pdf`, `pdf-cache get`, `self-update`, `setup`, `daemon` and `mcp`; in a playbook, those of its own steps among them, and no other |
| tool-finder | `ls` in both skills; also `echo`, `tr`, `head`, `wc` and `cut` in `which` |

The two guides for authors, `docs/plugin-file-schemas.md` and `CONTRIBUTING-PLAYBOOKS.md` of `safari-browser`, SHALL describe rules of this kind and name the test.

#### Scenario: A skill or command pre-approves a Bash command

- **WHEN** the test reads `allowed-tools` in the front matter of a file
- **THEN** it names each Bash rule that is not in the reviewed list

##### Example: rule in this repository

- **GIVEN** the Markdown files under `plugins/`
- **WHEN** the test runs
- **THEN** it finds Bash rules, and each one is in the reviewed list

##### Example: rules that fail

| `allowed-tools` | why it fails |
|---|---|
| `Bash`, `Bash(*)`, `Bash(:*)` | every command |
| `Bash(npm:*)`, `Bash(sed *)`, `Bash(git *)`, `Bash(safari-browser *)` | the command can run a program or write a file |
| `Bash(ls:*, cat:*)` | one rule that matches no command |
| `Bash(ls*)` | also matches other programs, such as `lsof` |
| `Bash(codesign -dv *)` | the command can write a file |
| `Bash(sqlite3 -readonly -safe *)` | with `-nonce` the command can run a program |
| `Bash(${CLAUDE_PLUGIN_ROOT}/scripts/x.sh *)` | not in the list |

Each of them fails in a line, in a list, in quotes, after an empty line or a comment, on a continued line that is not indented, and with Windows line endings.

##### Example: text that is no rule

- **GIVEN** the word `Bash` in the text of a skill, in its description, in a comment, or as a part of `BashOutput`
- **WHEN** the test reads the file
- **THEN** it finds no rule

#### Scenario: A skill of safari-browser uses a subcommand

- **WHEN** a step of the main skill or of a playbook runs `safari-browser`
- **THEN** the skill has a rule for that subcommand, or the table above leaves it out and the user is asked

##### Example: steps of the skills

- **GIVEN** the commands in the four skills of `safari-browser`: each `safari-browser` followed by a word, in a code block or between backticks
- **WHEN** the test compares them with the rules of the skill
- **THEN** each rule is for one subcommand that the table allows, each other subcommand in a command is one that the table leaves out, and a playbook has no rule that none of its commands uses


<!-- @trace
source: idd-228-batch-ocr-uses-bestocr
updated: 2026-12-24
code:
  - docs/plugin-file-schemas.md
  - plugins/batch-ocr/skills/batch-ocr/SKILL.md
  - plugins/batch-ocr/commands/batch-ocr-status.md
  - plugins/batch-ocr/commands/batch-ocr-resume.md
  - plugins/batch-ocr/CHANGELOG.md
  - plugins/che-creative-suite/CHANGELOG.md
  - plugins/batch-ocr/scripts/batch-ocr.sh
  - plugins/batch-ocr/commands/batch-ocr.md
  - plugins/batch-ocr/scripts/ensure-tunnel.sh
tests:
  - tests/batch-ocr/test_batch_ocr.py
  - tests/safari-browser/test_guidance.py
  - tests/batch-ocr/test_resume.py
  - tests/repo/test_allowed_tools.py
-->

---
### Requirement: A skill writes the command that it pre-approves

Claude Code compares a rule with a command as text, quotation marks included. A skill or command that pre-approves a program of its plugin SHALL show the command with the same text as the rule up to the `*`, and that program SHALL be a file of the plugin that can run. `/dropbox-ignore` SHALL tell Claude to write the path itself, or `.` for the current directory, because a command with a variable is not pre-approved. It SHALL show the path in single quotation marks: the program reads only its first argument, and the shell changes nothing between them.

#### Scenario: A skill pre-approves a program of its plugin

- **WHEN** a rule names a program under `${CLAUDE_PLUGIN_ROOT}`
- **THEN** the text of the skill holds that command, and it runs without a prompt

##### Example: rule and command agree

- **GIVEN** the rule of `che-dropbox-ignore`
- **WHEN** the test compares it with the text of the command
- **THEN** the text holds the command as the rule writes it, and the program is there and can run

---
### Requirement: Pre-approved writes are reviewed

A rule for `Write`, `Edit`, `MultiEdit` or `NotebookEdit` in `allowed-tools` lets Claude write files without asking the user. Every such rule in the front matter of a Markdown file under `plugins/` SHALL be in the list of reviewed writes in `tests/repo/test_allowed_tools.py`, with the reason, and the test SHALL fail for any other. The list is empty now. A rule may be added only as `Edit(path)`. The path SHALL be made of names, after `~/`, `//`, `./` or nothing, and it may end with `/**`, `/*` or `/*` and an extension. It SHALL hold a folder, `~/` or `//`: a name alone, also after `./`, can match a file of that name in every folder. The test SHALL fail for any other form in the list.

This requirement is about these four tools. The tools of MCP servers, some of which write files too, are in the spec `skill-files`.

`docs/plugin-file-schemas.md` SHALL say that `Edit(path)` is the way to limit the path for all of these tools, that `Write(path)` has no effect, what the path starts from, that a path with one slash in front is not an absolute path, and that the path needs a folder.

#### Scenario: A skill or command pre-approves a tool that writes files

- **WHEN** the test reads `allowed-tools` in the front matter of a file
- **THEN** it names each rule for a tool that writes files and is not in the list

##### Example: no write is pre-approved in this repository

- **GIVEN** the Markdown files under `plugins/`
- **WHEN** the test runs
- **THEN** it finds no such rule

##### Example: write rules that fail

| `allowed-tools` | what it would allow |
|---|---|
| `Write`, `Edit`, `MultiEdit`, `NotebookEdit` | any file, outside the project too |
| `Write(*)`, `Edit(*)` | any file of the project |
| `Write(docs/**)` | nothing: the rule has no effect |
| `Edit(docs/**)`, `Edit(//tmp/**)`, `Edit(~/x y/**)` | the files in that path; not in the list |

Each of them fails in every way of writing a list that the rules for Bash are tried in.

##### Example: forms for the list

| rule | may be added |
|---|---|
| `Edit(out/**)`, `Edit(./out/a/**)`, `Edit(~/x y/**)`, `Edit(//tmp/a.txt)`, `Edit(~/a.txt)`, `Edit(out/config.json)`, `Edit(..x/*.md)` | after a review |
| `Edit(*)`, `Edit(?*)`, `Edit(.*)`, `Edit({*,.*})`, `Edit(~/**)`, `Edit(//**)`, `Edit(a*/**)`, `Edit(a/**/b)` | no: a part that is not a name |
| `Edit(../**)`, `Edit(a/../**)`, `Edit(/out/**)`, `Edit(~/~/**)` | no: the path does not say where it leads |
| `Edit(config.json)`, `Edit(./config.json)` | no: a name without a folder |
| `Write`, `Edit`, `Write(out/**)` | no |

##### Example: text that is no write rule

- **GIVEN** the word `Write` or `Edit` in the text of a skill, in its description, in a comment, in the command of a Bash rule, or as a part of the name of another tool
- **WHEN** the test reads the file
- **THEN** it finds no rule

<!-- @trace
source: idd-228-batch-ocr-uses-bestocr
updated: 2026-12-24
code:
  - docs/plugin-file-schemas.md
  - plugins/batch-ocr/skills/batch-ocr/SKILL.md
  - plugins/batch-ocr/commands/batch-ocr-status.md
  - plugins/batch-ocr/commands/batch-ocr-resume.md
  - plugins/batch-ocr/CHANGELOG.md
  - plugins/che-creative-suite/CHANGELOG.md
  - plugins/batch-ocr/scripts/batch-ocr.sh
  - plugins/batch-ocr/commands/batch-ocr.md
  - plugins/batch-ocr/scripts/ensure-tunnel.sh
tests:
  - tests/batch-ocr/test_batch_ocr.py
  - tests/safari-browser/test_guidance.py
  - tests/batch-ocr/test_resume.py
  - tests/repo/test_allowed_tools.py
-->