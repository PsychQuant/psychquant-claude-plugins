## MODIFIED Requirements

### Requirement: The hooks carry the same command builder

The functions that read the latest version, compare two versions, ask an installed program for its version and build the command SHALL be byte-identical in the five SessionStart hooks, because each plugin is installed on its own and cannot load a file of another plugin. The same holds for the function that builds the command of a first install in the hooks of `che-apple-notes-mcp` and `che-things-mcp`.

#### Scenario: One copy is changed alone

- **WHEN** one of the functions differs between two hooks
- **THEN** the test suite fails

##### Example: five identical copies

- **GIVEN** the five hook files
- **WHEN** each of the four functions is extracted from each, and the one for a first install from the two hooks that have it
- **THEN** the texts of each function are equal and not empty

### Requirement: A hook offers only a newer version

A hook SHALL print an update command only when the latest version is newer than the installed one, compared number by number, because `releases/latest` can name the release before the newest one for some minutes after a release, and because a user can have a build that is newer than the release. It SHALL read the installed version as the first text of three numbers separated by dots in the answer of the program, and SHALL give the program nothing of its own standard input when it asks `CheZoteroMCP` or `gfh`. An answer without such a text is no version. Each of the five hooks SHALL end a program that has not ended after 2 seconds, and the child processes it waits for, also when they ignore SIGTERM and when the caller of the hook ignores SIGALRM. It SHALL read the version also on a system without a `timeout` command, as macOS 26 and before are.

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
- **WHEN** each of the five hooks runs, with SIGALRM ignored and not ignored, and with a child process that ignores SIGTERM and one that does not
- **THEN** each ends before the child process would, and the child process no longer runs

### Requirement: The wrapper of agent-cacher installs two programs

The plugin `agent-cacher` has two programs in one release, the command `cacher` and the server `cacher-mcp`. Its wrapper SHALL install, check, record and keep each of them as the requirements above say, on its own, so that a failed download of one changes nothing for the other. It SHALL start the server also when `cacher` could not be installed, because the server does not run it, and SHALL then print the reason. Only when no `cacher-mcp` is there SHALL it end with status 1.

The server SHALL NOT wait for `cacher`: the wrapper looks after `cacher-mcp` first, and then after `cacher` in the background, while the server runs. What it says about `cacher` SHALL still go to standard error, and nothing in the background SHALL hold or write to the standard output of the server. Only one session at a time SHALL look after `cacher` in the background; another one that starts meanwhile SHALL say so and leave it alone. The lock is on `~/bin`, which the wrapper creates when it is missing; where the system cannot lock it, the wrapper SHALL install all the same. Whatever interrupts the background install, `cacher` SHALL be the complete old or the complete new program, the record SHALL NOT be written before the new program is in its place, and the next session SHALL be able to install. SIGHUP or SIGTERM SHALL also leave no partial file.

#### Scenario: A plugin has two programs

- **WHEN** the wrapper of `agent-cacher` starts
- **THEN** it looks after both programs and starts the server

##### Example: both programs are installed and updated

- **GIVEN** an empty `~/bin`, or version 1.0.0 of both programs installed and recorded as 0.0.1
- **WHEN** the wrapper starts twice
- **THEN** the first start asks for the server first and installs both with new inodes, records the wanted version for each and runs the new server, `~/bin` holds only the two programs and their records, and the second start sends no request

##### Example: neither program can be downloaded

- **GIVEN** both programs installed in version 1.0.0, one of them or none, and a name that cannot be resolved, a transfer that stops part-way, status 500, or a page in place of the file
- **WHEN** the wrapper starts
- **THEN** it names the reason for each program, the installed ones keep their inodes and records, it runs version 1.0.0 of the server when that is installed, and it ends with status 1 otherwise

##### Example: one program cannot be downloaded

- **GIVEN** version 1.0.0 of both programs installed, or neither, and a transfer that fails for one of the two only
- **WHEN** the wrapper starts
- **THEN** it installs and records the other one, names the reason for the one that failed and keeps its installed copy and record, and it starts the server that is installed then, or ends with status 1 when there is none

##### Example: server installed elsewhere

- **GIVEN** an empty `~/bin`, version 1.0.0 of `cacher-mcp` in `~/.local/bin` or in a source build, and a network or none
- **WHEN** the wrapper starts
- **THEN** it runs that copy of the server and sends no request for `cacher-mcp`, and it installs `cacher` when there is a network

##### Example: old session with two programs

- **GIVEN** version 1.0.0 of both programs installed, or neither, and `.orphaned_at` in the directory of the plugin
- **WHEN** the wrapper starts
- **THEN** it runs version 1.0.0 of the server, sends no request and replaces neither program when they are installed, and otherwise installs both and runs the new server

#### Scenario: The server does not need the command

- **WHEN** the wrapper has to download `cacher` and the server is installed
- **THEN** the server starts without waiting for the download

##### Example: server starts during the download

- **GIVEN** the wanted version of the server installed, no `cacher` or version 1.0.0 of it, and a download of `cacher` that waits
- **WHEN** the wrapper starts
- **THEN** the server runs and its standard output ends while the download still waits, and after the download `cacher` is in the wanted version, with its record and no other file, and standard error says so

##### Example: two sessions start together

- **GIVEN** the wanted version of the server installed, no `cacher`, and a first session whose download of `cacher` waits
- **WHEN** a second session starts, and a third one after the download
- **THEN** the second one runs the server and says that another session is looking after `cacher`, the file of `cacher` is requested once in all, and the third one sends no request

##### Example: directory that cannot be locked

- **GIVEN** the wanted version of the server installed, no `cacher`, and a system on which the lock cannot be asked for
- **WHEN** the wrapper starts
- **THEN** the server runs, and `cacher` is installed with its record

##### Example: session ends during the download

- **GIVEN** the wanted version of the server and version 1.0.0 of `cacher` installed, and a download of `cacher` that stops part-way
- **WHEN** SIGHUP, SIGTERM or SIGKILL reaches the process group of the wrapper, and a new session starts
- **THEN** `cacher` keeps its inode and record, a partial file is left only after SIGKILL, and the new session installs the wanted version
