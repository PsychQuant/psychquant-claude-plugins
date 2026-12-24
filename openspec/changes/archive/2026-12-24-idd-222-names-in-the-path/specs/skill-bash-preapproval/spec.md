## MODIFIED Requirements

### Requirement: Pre-approved writes are reviewed

A rule for `Write`, `Edit`, `MultiEdit` or `NotebookEdit` in `allowed-tools` lets Claude write files without asking the user. Every such rule in the front matter of a Markdown file under `plugins/` SHALL be in the list of reviewed writes in `tests/repo/test_allowed_tools.py`, with the reason, and the test SHALL fail for any other. The list is empty now. A rule may be added only as `Edit(path)`. The path SHALL be made of names, after `~/`, `//`, `./` or nothing, and it may end with `/**`, `/*` or `/*` and an extension. The test SHALL fail for any other form in the list.

This requirement is about these four tools. The tools of MCP servers, some of which write files too, are in the spec `skill-files`.

`docs/plugin-file-schemas.md` SHALL say that `Edit(path)` is the way to limit the path for all of these tools, that `Write(path)` has no effect, what the path starts from, and that a path with one slash in front is not an absolute path.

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
| `Edit(out/**)`, `Edit(./out/a/**)`, `Edit(~/x y/**)`, `Edit(//tmp/a.txt)`, `Edit(..x/*.md)` | after a review |
| `Edit(*)`, `Edit(?*)`, `Edit(.*)`, `Edit({*,.*})`, `Edit(~/**)`, `Edit(//**)`, `Edit(a*/**)`, `Edit(a/**/b)` | no: a part that is not a name |
| `Edit(../**)`, `Edit(a/../**)`, `Edit(/out/**)`, `Edit(~/~/**)` | no: the path does not say where it leads |
| `Write`, `Edit`, `Write(out/**)` | no |

##### Example: text that is no write rule

- **GIVEN** the word `Write` or `Edit` in the text of a skill, in its description, in a comment, in the command of a Bash rule, or as a part of the name of another tool
- **WHEN** the test reads the file
- **THEN** it finds no rule
