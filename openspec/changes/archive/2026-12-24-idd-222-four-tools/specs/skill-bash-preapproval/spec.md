## MODIFIED Requirements

### Requirement: Pre-approved writes are reviewed

A rule for `Write`, `Edit`, `MultiEdit` or `NotebookEdit` in `allowed-tools` lets Claude write files without asking the user. Every such rule in the front matter of a Markdown file under `plugins/` SHALL be in the list of reviewed writes in `tests/repo/test_allowed_tools.py`, with the reason, and the test SHALL fail for any other. The list is empty now. A rule may be added only as `Edit(path)` with a path that names a folder or a file, and the test SHALL fail for any other form in the list.

This requirement is about these four tools. The tools of MCP servers, some of which write files too, are in the spec `skill-files`.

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

##### Example: forms for the list

| rule | may be added |
|---|---|
| `Edit(out/**)`, `Edit(./out/**)`, `Edit(~/x y/**)`, `Edit(//tmp/a.txt)` | after a review |
| `Edit(*)`, `Edit(**/a)`, `Edit(./**)`, `Edit(~/**)`, `Edit(//**)`, `Edit(../**)` | no: the path does not start with a name |
| `Write`, `Edit`, `Write(out/**)` | no |

##### Example: text that is no write rule

- **GIVEN** the word `Write` or `Edit` in the text of a skill, in its description, in a comment, in the command of a Bash rule, or as a part of the name of another tool
- **WHEN** the test reads the file
- **THEN** it finds no rule
