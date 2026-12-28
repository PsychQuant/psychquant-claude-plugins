# che-things-mcp Plugin

Claude Code plugin for Things 3 task management via AppleScript.

## Features

- **47 MCP Tools**: Complete task, project, area, and tag management
- **Skills**: Comprehensive task management workflow guide
- **Commands**: Quick shortcuts for common operations
- **Auto-detection**: Automatically finds installed MCP binary
- **Setup check**: Warns if MCP is not installed on session start

## Installation

### Step 1: Install MCP Server (if not already installed)

```bash
# Download to a new file and print its SHA-256
mkdir -p ~/bin
curl -fL https://github.com/kiki830621/che-things-mcp/releases/latest/download/CheThingsMCP -o ~/bin/CheThingsMCP.new && shasum -a 256 ~/bin/CheThingsMCP.new
```

Compare the value with the `sha256:` value next to `CheThingsMCP` on the [latest release page](https://github.com/kiki830621/che-things-mcp/releases/latest). When they are equal, put the file in place:

```bash
chmod +x ~/bin/CheThingsMCP.new && mv -f ~/bin/CheThingsMCP.new ~/bin/CheThingsMCP
```

Or download `.mcpb` from [Releases](https://github.com/kiki830621/che-things-mcp/releases) for one-click install.

Things 3 is controlled through Apple Events, so macOS asks for the **Automation** permission (not Accessibility). If a tool call fails with `Not authorized to send Apple events`:

1. Open System Settings > Privacy & Security > Automation, find the app that launches the server (Claude Desktop, Claude Code, your terminal app or your editor) and turn on **Things 3** under it.
2. If that app has no entry: open Things 3 and run `~/bin/CheThingsMCP --setup` in the terminal app you use, and click Allow. That grants the terminal app only; an app that starts the server by itself still needs its own entry from step 1.
3. `~/bin/CheThingsMCP --print-tcc-path` shows the current status without a dialog.

To update an installed binary, run the same steps again. Do not download straight onto `~/bin/CheThingsMCP`: when a server is running from that file, macOS kills every server started from it afterwards, and an interrupted download leaves you without a working version.

### Step 2: Install Plugin

#### Method A: Plugin Directory (Development)

```bash
claude --plugin-dir /path/to/che-things-mcp/plugin
```

#### Method B: Add to Settings

Add to `~/.claude/settings.json`:

```json
{
  "plugins": [
    "/path/to/che-things-mcp/plugin"
  ]
}
```

## Auth Token

Only `add_checklist_items` and `set_checklist_items` need the auth token of Things 3. Store it once; it is kept in the macOS keychain, across restarts and updates.

1. Run this in a terminal:

   ```bash
   ~/bin/CheThingsMCP --store-auth-token
   ```

2. When it asks, copy the token in Things 3 (Settings > General > Enable Things URLs > Manage), paste it and press Return. It is not shown. Do not type the token after the command: nothing is stored then, and the token stays in the shell history.
3. Ask Claude to run `check_auth_status`. It says where the token comes from, never what it is: `"source": "keychain"` means that it is stored. `"environment"` means that the variable `THINGS3_AUTH_TOKEN` is set where the server is configured: it goes first, also when the keychain has a token. `"none"` means that there is no token, and `"unknown"` that the keychain could not be read.

To replace the token, run the same command again. The tool `set_auth_token` stores a token only while there is none, and the token then passes through the conversation. The command needs CheThingsMCP 1.8.0 or later (`~/bin/CheThingsMCP --version`); an older one starts the server instead of asking.

## How It Works

The plugin automatically detects your MCP installation from these locations:
- `~/bin/CheThingsMCP`
- `/usr/local/bin/che-things-mcp`
- `~/Library/Application Support/Claude/mcp-servers/che-things-mcp/` (MCPB)

A **SessionStart hook** checks if the MCP is properly installed and shows setup instructions if needed.

## Included Components

### MCP Server

| Server | Description |
|--------|-------------|
| `che-things-mcp` | Things 3 task management via AppleScript |

### Skills

| Skill | Description |
|-------|-------------|
| `task-management` | Comprehensive guide for Things 3 operations |

### Commands

| Command | Description |
|---------|-------------|
| `/today` | Show today's tasks |
| `/inbox` | Show inbox items |
| `/quick-task` | Create task from natural language |
| `/projects` | List all projects with task counts |
| `/upcoming` | Show upcoming scheduled tasks |

## Usage Examples

```
/today                        → See today's tasks
/inbox                        → View unprocessed items
/quick-task Buy groceries     → Quick task creation
/projects                     → Project overview
/upcoming                     → Future schedule
```

Or just ask naturally:
- "What's on my todo list today?"
- "Add a task to buy milk tomorrow"
- "Show my work projects"
- "Complete the task about meeting notes"

## Available Tools (47)

### List Access
- `get_inbox` - Inbox items
- `get_today` - Today's tasks
- `get_upcoming` - Scheduled tasks
- `get_anytime` - Anytime tasks
- `get_someday` - Someday tasks
- `get_logbook` - Completed tasks

### Task CRUD
- `add_todo` - Create task
- `update_todo` - Update task
- `complete_todo` - Complete task
- `delete_todo` - Delete task
- `search_todos` - Search tasks
- `cancel_todo` - Cancel task

### Project Management
- `get_projects` - List projects
- `add_project` - Create project
- `update_project` - Update project
- `delete_project` - Delete project
- `cancel_project` - Cancel project

### Area & Tag Management
- `get_areas` / `add_area` / `update_area` / `delete_area`
- `get_tags` / `add_tag` / `update_tag` / `delete_tag`

### Batch Operations
- `create_todos_batch` - Create multiple tasks
- `complete_todos_batch` - Complete multiple tasks
- `delete_todos_batch` - Delete multiple tasks
- `move_todos_batch` - Move multiple tasks
- `update_todos_batch` - Update multiple tasks

### Move Operations
- `move_todo` - Move task to list/project
- `move_project` - Move project to area

### UI Control
- `show_todo` - Show task in Things 3
- `show_project` - Show project in Things 3
- `show_list` - Show list in Things 3
- `show_quick_entry` - Open Quick Entry panel
- `edit_todo` - Edit task in Things 3
- `edit_project` - Edit project in Things 3

### Checklist Management
- `add_checklist_items` - Add checklist items
- `set_checklist_items` - Replace checklist items

### Advanced Queries
- `get_todos_in_project` - Tasks in specific project
- `get_todos_in_area` - Tasks directly in specific area, without its projects
- `get_projects_in_area` - Projects in specific area
- `get_selected_todos` - Currently selected tasks

### Utility
- `empty_trash` - Empty Things 3 trash
- `log_completed_now` - Move completed to Logbook
- `set_auth_token` - Store the auth token when there is none; never replaces one
- `check_auth_status` - Check whether there is an auth token, and where it comes from

## Permissions

This plugin requires macOS permissions:
- **Automation** (Apple Events): Required to control Things 3. This is not the Accessibility permission. See the Installation section above for what to do when a call is refused.

## Version

Plugin version: 2.0.0 (MCP server version: 2.0.0; on macOS 13 and 14 the plugin installs 1.8.0)

### Changelog

- **2.0.0** (2026-12-26) — macOS 15 is required; on an older macOS the plugin installs 1.8.0. An idle server no longer uses the CPU, and MCP 2026-07-28 is served next to the older versions.
- **1.8.0** (2026-12-25) — The auth token can stay in the macOS keychain (see [Auth Token](#auth-token)). Dates are stored as the day that was given, in every region; a date that could mean two days is refused. `search_todos` and four other tools read in bulk. Details in the [upstream CHANGELOG](https://github.com/PsychQuant/che-things-mcp/blob/main/CHANGELOG.md)
- **1.7.1** (2026-10-19) — Tool calls no longer stall for minutes: AppleScript runs on the main thread, and `get_tags` / `get_areas` read in bulk. Tool calls now run one at a time, so a slow tool delays the others. Details in the [upstream CHANGELOG](https://github.com/PsychQuant/che-things-mcp/blob/main/CHANGELOG.md)
- **1.7.0** (2026-10-18) — Binary is Developer ID signed and notarized; Automation permission diagnostics (`--setup`, `--print-tcc-path`, actionable error instead of the raw `-1743`); the update hint removes the old binary first. Details in the [upstream CHANGELOG](https://github.com/PsychQuant/che-things-mcp/blob/main/CHANGELOG.md)
- **1.6.2** (2026-04-22) — Wrapper auto-download now version-aware (re-downloads when `~/bin/CheThingsMCP` lags upstream)
- **1.6.1** — Earlier patch releases tracked in [upstream CHANGELOG](https://github.com/PsychQuant/che-things-mcp/blob/main/CHANGELOG.md)

## Author

Created by **Che Cheng** ([@kiki830621](https://github.com/kiki830621))
