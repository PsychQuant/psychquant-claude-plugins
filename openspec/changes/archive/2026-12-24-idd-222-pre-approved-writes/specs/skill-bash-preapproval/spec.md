## ADDED Requirements

### Requirement: Pre-approved writes are reviewed

A rule for `Write`, `Edit`, `MultiEdit` or `NotebookEdit` in `allowed-tools` lets Claude write files without asking the user. Every such rule in the front matter of a Markdown file under `plugins/` SHALL be in the list of reviewed writes in `tests/repo/test_allowed_tools.py`, with the reason, and the test SHALL fail for any other. The list is empty now: no skill, command or agent SHALL pre-approve writing. A rule without a path, or with the path `*`, SHALL NOT be added.

`docs/plugin-file-schemas.md` SHALL say that `Edit(path)` is the way to limit the path for all of these tools, that `Write(path)` has no effect, and what the path starts from.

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

##### Example: text that is no write rule

- **GIVEN** the word `Write` or `Edit` in the text of a skill, in its description, in a comment, in the command of a Bash rule, or as a part of the name of another tool
- **WHEN** the test reads the file
- **THEN** it finds no rule
