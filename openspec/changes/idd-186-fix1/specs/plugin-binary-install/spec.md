## MODIFIED Requirements

### Requirement: Installs that run without the user follow the same steps

The automatic install in the `che-things-mcp` hook SHALL run the command that the hook's update line would contain. When it fails, the hook SHALL print the reason on standard output and SHALL end with status 0, because Claude Code passes on the output of a SessionStart hook only with that status. After the install the hook registers the binary with Claude Code when `claude mcp list` does not name it. It SHALL report the registration only when `claude mcp add` succeeded, after what `claude` said; otherwise it SHALL print that the binary is not registered, with what `claude` said or, when it said nothing, its exit status, and the command to register it by hand. The development install in the `gifthub` PostToolUse hook SHALL copy the build to a new file with mode 0755 and rename it over the installed path, and SHALL report success only when both steps succeeded.

#### Scenario: Automatic install of che-things-mcp

- **WHEN** the hook finds no installed `CheThingsMCP`
- **THEN** it installs the release, or shows why it could not

##### Example: automatic install succeeds and fails visibly

- **GIVEN** an empty home directory
- **WHEN** the hook runs once with an asset that answers 404 and then once with release 2.0.0 available
- **THEN** the first run names status 404 on standard output, ends with status 0 and installs nothing, and the second run installs version 2.0.0

##### Example: automatic install on a network with a login page

- **GIVEN** an empty home directory and a network that answers every request with an HTML page and status 200
- **WHEN** the hook runs
- **THEN** it says that the install failed because the download is not a program, and nothing is installed

##### Example: registration succeeds or fails

- **GIVEN** an empty home directory, and a `claude` whose `mcp add` succeeds with or without a text, fails with a text on standard error or on standard output, or ends with status 4 and no text
- **WHEN** the hook runs
- **THEN** it ends with status 0 and installs the binary each time, only the runs that succeed say that it is registered, each text is shown, a failure without one is shown as `claude ended with status 4`, and the command that a failure prints asks `claude` for the same registration

#### Scenario: Development install of gfh

- **WHEN** a release build of GiftHub succeeds
- **THEN** the installed `gfh` is replaced by rename

##### Example: development install replaces the inode

- **GIVEN** `gfh` 1.0.0 installed and a build that produced 2.0.0
- **WHEN** the PostToolUse hook runs
- **THEN** the installed path runs 2.0.0 with a new inode and mode 0755, and a copy that fails is reported as a failure
