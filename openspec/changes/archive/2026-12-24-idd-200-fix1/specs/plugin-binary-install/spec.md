## MODIFIED Requirements

### Requirement: A hook offers only a newer version

A hook SHALL print an update command only when the latest version is newer than the installed one, compared number by number, because `releases/latest` can name the release before the newest one for some minutes after a release, and because a user can have a build that is newer than the release. It SHALL read the installed version as the first text of three numbers separated by dots in the answer of the program, and SHALL give the program nothing of its own standard input when it asks `CheZoteroMCP` or `gfh`. An answer without such a text is no version. Each of the five hooks SHALL end a program that has not ended after 2 seconds, and the child processes in its process group, also when they ignore SIGTERM and when the caller of the hook ignores SIGALRM. This limit does not cover a process that moved to another process group, or one that a program leaves behind when it ends by itself. It SHALL read the version also on a system without a `timeout` command, as macOS 26 and before are.

When the installed program reports no version, the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-things-mcp` and `che-zotero-mcp` SHALL print no command and SHALL NOT repeat the answer. The hook of `gifthub` SHALL then say that `gfh` may be broken and SHALL print the command that installs the latest version, because `gfh` has no wrapper that would replace it.

#### Scenario: The latest release is older than the installed version

- **WHEN** the redirect of `releases/latest` names a version that is not newer than the installed one
- **THEN** the hook prints no command

##### Example: installed version is newer

- **GIVEN** version 0.4.0 installed and 0.3.0 as the latest release, 2.10.0 and 2.9.0, 2.0.0 and 2.0.0, or 2.9.0 and 2.10.0
- **WHEN** each of the five hooks runs
- **THEN** only the last pair gives an update command, which is for 2.10.0, and only the equal pair is called `(latest)` by the hooks of `che-apple-notes-mcp` and `che-things-mcp`

##### Example: answer with two versions

- **GIVEN** an installed program that answers `program v1.9.9 (built with swift 6.2.1)` only to `--version`, or to `version` when it is `gfh`, and 2.0.0 as the latest release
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
- **THEN** it reads the version all the same

##### Example: update without timeout

- **GIVEN** the tools of the system without `timeout`, version 1.0.0 installed, and 2.0.0 as the latest release
- **WHEN** each of the five hooks runs, and then the command it prints
- **THEN** it reports `1.0.0 → v2.0.0 available`, and the installed path runs version 2.0.0

#### Scenario: The installed program does not end

- **WHEN** a hook asks the installed program for its version and the program goes on running
- **THEN** the hook ends it after 2 seconds, with and without a `timeout` in `PATH`

##### Example: program that does not end

- **GIVEN** an installed program that waits for 40 seconds, with SIGTERM ignored and not ignored, on a system with `timeout` and on one without
- **WHEN** each of the five hooks runs
- **THEN** each ends before the program would and prints no message about the signal, the hook of `gifthub` says that `gfh` may be broken, and the others print no command

##### Example: child process and ignored signals

- **GIVEN** an installed program that starts a child process of 40 seconds and waits for it, on a system with `timeout` and on one without
- **WHEN** each of the five hooks runs, in all four combinations of SIGALRM ignored or not and a child process that ignores SIGTERM or does not
- **THEN** each ends before the child process would, and the child process no longer runs
