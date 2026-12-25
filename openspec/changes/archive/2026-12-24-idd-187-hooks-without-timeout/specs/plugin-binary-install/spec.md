## MODIFIED Requirements

### Requirement: Installs that run without the user follow the same steps

The automatic install in the `che-things-mcp` hook SHALL run the command that the hook's update line would contain. When it fails, the hook SHALL print the reason on standard output and SHALL end with status 0, because Claude Code passes on the output of a SessionStart hook only with that status. After the install the hook registers the binary with Claude Code when `claude mcp list` does not name it. It SHALL report the registration only when `claude mcp add` succeeded; otherwise it SHALL print that the binary is not registered, with what `claude` said or, when it said nothing, its exit status, and the command to register it by hand. The development install in the `gifthub` PostToolUse hook SHALL copy the build to a new file with mode 0755 and rename it over the installed path, and SHALL report success only when both steps succeeded.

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

- **GIVEN** an empty home directory, and a `claude` whose `mcp add` succeeds, fails with a text on standard error or on standard output, or ends with status 4 and no text
- **WHEN** the hook runs
- **THEN** it ends with status 0 and installs the binary each time, only the first run says that it is registered, the others show the text or `claude ended with status 4`, and the command they print asks `claude` for the same registration

#### Scenario: Development install of gfh

- **WHEN** a release build of GiftHub succeeds
- **THEN** the installed `gfh` is replaced by rename

##### Example: development install replaces the inode

- **GIVEN** `gfh` 1.0.0 installed and a build that produced 2.0.0
- **WHEN** the PostToolUse hook runs
- **THEN** the installed path runs 2.0.0 with a new inode and mode 0755, and a copy that fails is reported as a failure

### Requirement: The hooks carry the same command builder

The functions that read the latest version, compare two versions and build the command SHALL be byte-identical in the five SessionStart hooks, because each plugin is installed on its own and cannot load a file of another plugin. The same holds for the function that asks an installed program for its version in the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp`.

#### Scenario: One copy is changed alone

- **WHEN** one of the functions differs between two hooks
- **THEN** the test suite fails

##### Example: five identical copies

- **GIVEN** the five hook files
- **WHEN** each of the three functions is extracted from each, and the function that asks for the version from the three hooks that have it
- **THEN** the texts of each function are equal and not empty

### Requirement: A hook offers only a newer version

A hook SHALL print an update command only when the latest version is newer than the installed one, compared number by number, because `releases/latest` can name the release before the newest one for some minutes after a release, and because a user can have a build that is newer than the release. It SHALL read the installed version as the first text of three numbers separated by dots in the answer of the program, and SHALL give the program nothing of its own standard input when it asks `CheZoteroMCP` or `gfh`. An answer without such a text is no version. The hooks of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp` SHALL end a program that has not answered after 2 seconds, and SHALL read the version also on a system without a `timeout` command, as macOS 26 and before are.

When the installed program reports no version, the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-things-mcp` and `che-zotero-mcp` SHALL print no command and SHALL NOT repeat the answer. The hook of `gifthub` SHALL then say that `gfh` may be broken and SHALL print the command that installs the latest version, because `gfh` has no wrapper that would replace it.

#### Scenario: The latest release is older than the installed version

- **WHEN** the redirect of `releases/latest` names a version that is not newer than the installed one
- **THEN** the hook prints no command

##### Example: installed version is newer

- **GIVEN** version 0.4.0 installed and 0.3.0 as the latest release, 2.10.0 and 2.9.0, 2.0.0 and 2.0.0, or 2.9.0 and 2.10.0
- **WHEN** each of the five hooks runs
- **THEN** only the last pair gives an update command, which is for 2.10.0, and only the equal pair is called `(latest)` by the hooks of `che-apple-notes-mcp` and `che-things-mcp`

##### Example: answer with two versions

- **GIVEN** an installed program that answers `program v1.9.9 (built with swift 6.2.1)`, and 2.0.0 as the latest release
- **WHEN** each of the five hooks runs
- **THEN** it reports `1.9.9 → v2.0.0 available`

#### Scenario: The installed program does not report a version

- **WHEN** the answer of the program holds no three numbers separated by dots
- **THEN** the hook does not take the answer for a version

##### Example: server that answers with an error

- **GIVEN** an installed server that answers `--version` with a JSON error, as version 1.17.2 of `CheZoteroMCP` does
- **WHEN** the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-things-mcp` and `che-zotero-mcp` run
- **THEN** the output contains neither a command nor the error

##### Example: broken gfh

- **GIVEN** a `gfh` that a signal ends, that ends with status 1, that is a web page, or that is empty, and a version lookup that works or fails
- **WHEN** the `gifthub` hook runs and its command is executed
- **THEN** the output contains `gfh may be broken`, it contains `not checked` only when the lookup failed, and the installed path runs version 2.0.0

##### Example: nothing on standard input

- **GIVEN** an installed `CheZoteroMCP` or `gfh` that writes what it reads from standard input to a file
- **WHEN** its hook runs with the event of the session on standard input
- **THEN** the file is empty

#### Scenario: The system has no timeout command

- **WHEN** a hook asks the installed program for its version and there is no `timeout` in `PATH`
- **THEN** it reads the version, and still ends a program that does not answer

##### Example: update without timeout

- **GIVEN** the tools of the system without `timeout`, version 1.0.0 installed, and 2.0.0 as the latest release
- **WHEN** each of the five hooks runs, and then the command it prints
- **THEN** it reports `1.0.0 → v2.0.0 available`, and the installed path runs version 2.0.0

##### Example: program that does not end

- **GIVEN** an installed program that waits for 40 seconds, on a system with `timeout` and on one without
- **WHEN** the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp` run
- **THEN** each ends before the program would, and prints neither a command nor a message about the signal
