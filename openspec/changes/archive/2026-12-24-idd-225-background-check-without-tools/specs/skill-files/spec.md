## MODIFIED Requirements

### Requirement: MCP tools have the names of the plugin

Each MCP tool in the front matter of a Markdown file under `plugins/` SHALL have the name `mcp__plugin_<plugin>_<server>__<tool>`, for a server in the `.mcp.json` of the same plugin, or for a server of another plugin that the test lists for it. A skill or command SHALL pre-approve a tool only when it is in the reviewed list of the test. That list SHALL hold only tools that read or show something, or add something new. A tool that also replaces, moves, completes, deletes or takes back what is there, writes or uploads a file, publishes, sends, or changes a setting SHALL NOT be in it, whatever its name and its description say, and neither SHALL `*` for the tools of a server: Claude Code then asks the user. The only exception SHALL be `get_updates` of the server `telegram-bot`: it reads messages, and also tells Telegram that those before its `offset` were read. The guide `docs/plugin-file-schemas.md` SHALL describe both rules and name the test.

#### Scenario: A skill or command names an MCP tool

- **WHEN** the test reads the front matter of a file
- **THEN** it names each tool that does not follow the rules above

##### Example: tools in this repository

- **GIVEN** the Markdown files under `plugins/`
- **WHEN** the test runs
- **THEN** it finds no wrong tool

##### Example: names that fail

| tool in a command of the plugin `a-mcp` with the server `a`, when `get_it` is in the list | fails |
|---|---|
| `mcp__plugin_a-mcp_a__get_it` | no |
| `mcp__a-mcp__get_it`, `mcp__a__get_it` | yes: old names |
| `mcp__plugin_a-mcp_b__get_it` | yes: no such server |
| `mcp__plugin_a-mcp_a__delete_it`, `mcp__plugin_a-mcp_a__set_it` | yes: not in the list |
| `mcp__plugin_a-mcp_a__*`, `mcp__plugin_a-mcp_a` | yes: every tool of the server |
