## ADDED Requirements

### Requirement: A hook offers only a newer version

A hook SHALL print an update command only when the latest version is newer than the installed one, compared number by number, because `releases/latest` can name the release before the newest one for some minutes after a release, and because a user can have a build that is newer than the release. It SHALL read the installed version as the first text of three numbers separated by dots in the answer of the program, and SHALL give the program nothing of its own standard input when it asks `CheZoteroMCP` or `gfh`. An answer without such a text is no version.

When the installed program reports no version, the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-things-mcp` and `che-zotero-mcp` SHALL print no command and SHALL NOT repeat the answer. The hook of `gifthub` SHALL then say that `gfh` may be broken and SHALL print the command that installs the latest version, because `gfh` has no wrapper that would replace it.

#### Scenario: The latest release is older than the installed version

- **WHEN** the redirect of `releases/latest` names a version that is not newer than the installed one
- **THEN** the hook prints no command

##### Example: installed version is newer

- **GIVEN** version 0.4.0 installed and 0.3.0 as the latest release, 2.10.0 and 2.9.0, 2.0.0 and 2.0.0, or 2.9.0 and 2.10.0
- **WHEN** each of the five hooks runs
- **THEN** only the last pair gives an update command, which is for 2.10.0, and only the equal pair is called `(latest)` by the hooks of `che-apple-notes-mcp` and `che-things-mcp`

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

## MODIFIED Requirements

### Requirement: The download is checked before it replaces the installed binary

A version is three numbers separated by dots, and its release is tagged `v<version>`. When the hook knows the latest version, the command SHALL download the asset from the release tagged `v<version>` and SHALL compare the SHA-256 of the download with the value published for that version before the rename. The hook SHALL read the value from the release's `<asset>.sha256` file, and otherwise from the digest the release page lists for that asset, without a call to `api.github.com`. When neither gives a value, the hook SHALL still print a command and SHALL state that the download is not checked. A command without a comparison SHALL refuse a file that does not begin like a program, in the way the wrappers do, because a network can answer every request with a page of its own. When the hook does not know the latest version, the command SHALL download the asset of the latest release without a comparison, and the hook SHALL state that the download is not checked.

`curl` reads the settings in `~/.curlrc` also for a hook and for the printed command, because they can hold a proxy. The settings `fail`, `fail-with-body`, `no-clobber`, `verbose` and `remote-time` there SHALL NOT change whether a hook finds the checksum, what its command installs or refuses, or which files the command leaves.

#### Scenario: The checksum does not match

- **WHEN** the downloaded file has another SHA-256 than the published one
- **THEN** the command ends with a non-zero status, shows the mismatch, and leaves the installed binary unchanged

##### Example: wrong content is refused

- **GIVEN** version 1.0.0 installed and a published checksum that belongs to other content
- **WHEN** the printed command runs
- **THEN** the exit status is not 0, the output contains `FAILED`, and the installed path still runs version 1.0.0 with the same inode

#### Scenario: The checksum is only on the release page

- **WHEN** the release has no `<asset>.sha256` file and its page lists a digest for each asset
- **THEN** the command contains the digest of the plugin's asset and not the digest of another asset

##### Example: digest from the release page

- **GIVEN** a release page that lists another asset first, then the plugin's asset, each with a digest
- **WHEN** a hook prints its update command
- **THEN** the command contains the digest listed for the plugin's asset

#### Scenario: No checksum is published

- **WHEN** neither the `<asset>.sha256` file nor the release page gives a digest for the asset
- **THEN** the hook prints a command without a comparison and a line that says so

##### Example: unchecked download is announced

- **GIVEN** a release page that lists a digest for another asset only
- **WHEN** a hook prints its update command
- **THEN** the output contains `not checked`, and the command installs version 2.0.0

#### Scenario: The latest version is unknown

- **WHEN** a hook that prints an install command cannot read the latest version
- **THEN** the command downloads from `releases/latest/download`, and the hook says that the download is not checked

##### Example: version lookup fails before a first install

- **GIVEN** an empty home directory, a version lookup that answers an error, and a release that publishes a checksum
- **WHEN** the `che-apple-notes-mcp` hook or the `gifthub` hook runs and its command is executed
- **THEN** the output contains `releases/latest/download` and `not checked`, and the installed path runs version 2.0.0

#### Scenario: A page comes in place of an unchecked download

- **WHEN** a command without a comparison gets status 200 and a text that is not the file
- **THEN** it refuses the file and says so

##### Example: page for a printed command

- **GIVEN** version 1.0.0 installed, a release without a published checksum, and a network that answers with an HTML page, with a text or with nothing when the command runs
- **WHEN** the command printed by each of the five hooks runs under bash and under zsh
- **THEN** the exit status is not 0, the output contains `the download is not a program`, and the installed path still runs version 1.0.0 with the same inode

##### Example: both kinds of Mach-O file from a printed command

- **GIVEN** version 1.0.0 installed, and a release without a published checksum that begins with `ca fe ba be` or with `cf fa ed fe`
- **WHEN** the command printed by each of the five hooks runs under bash and under zsh
- **THEN** the exit status is 0, and the installed file has the content of the release

#### Scenario: The user has settings for the curl of a printed command

- **WHEN** `~/.curlrc` holds one of the settings named above, or several of them
- **THEN** the hook and its command work as without them

##### Example: hook settings in curlrc

- **GIVEN** the real `curl`, version 1.0.0 installed, and none of the settings, each of the five, or `fail-with-body`, `no-clobber`, `verbose` and `remote-time` together
- **WHEN** the command printed by the `che-apple-notes-mcp` hook runs under bash and under zsh, with a checksum in the `.sha256` file, only on the release page, not published or of other content, with an asset that answers 404, and with a server that cannot be reached
- **THEN** in the first three cases the installed path runs version 2.0.0 and no other file is left, in the other three the exit status is not 0, the output names the mismatch, the status or the error of `curl`, and version 1.0.0 is unchanged, and the output of the hook contains `not checked` only when no checksum is published

---
### Requirement: A failed download keeps the installed version and shows the reason

When the download fails, or a hang-up, an interrupt or a termination signal reaches the shell and `curl` during it, the command SHALL end with a non-zero status, SHALL leave the installed binary unchanged, and SHALL remove its temporary file. When a step fails, the command SHALL show the error of that step; for a server that answers with another status than 200, that is the status.

#### Scenario: The release file is not available

- **WHEN** the server answers with an error status
- **THEN** the installed binary still runs and the error is visible

##### Example: download answers 404

- **GIVEN** version 1.0.0 installed and a release whose asset answers 404
- **WHEN** the printed command runs
- **THEN** the exit status is not 0, the output contains `HTTP 404`, and the installed path still runs version 1.0.0

#### Scenario: The transfer stops part-way

- **WHEN** the connection ends before the whole file arrived
- **THEN** the installed binary still runs and the partial file is gone

##### Example: download is cut off

- **GIVEN** version 1.0.0 installed and a server that sends the first third of the file
- **WHEN** the printed command runs
- **THEN** the exit status is not 0, the installed path still runs version 1.0.0, and the directory holds no other new file

#### Scenario: The user interrupts the download

- **WHEN** the shell and `curl` receive a signal while the file is being transferred
- **THEN** the installed binary still runs and the partial file is gone

##### Example: signal during the download

- **GIVEN** version 1.0.0 installed and a server that stops sending after the first third of the file
- **WHEN** SIGHUP, SIGINT or SIGTERM reaches the process group of the printed command, under bash and under zsh
- **THEN** the exit status is not 0, the installed path still runs version 1.0.0, and the directory holds no other new file

---
### Requirement: Installs that run without the user follow the same steps

The automatic install in the `che-things-mcp` hook SHALL run the command that the hook's update line would contain. When it fails, the hook SHALL print the reason on standard output and SHALL end with status 0, because Claude Code passes on the output of a SessionStart hook only with that status. The development install in the `gifthub` PostToolUse hook SHALL copy the build to a new file with mode 0755 and rename it over the installed path, and SHALL report success only when both steps succeeded.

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

#### Scenario: Development install of gfh

- **WHEN** a release build of GiftHub succeeds
- **THEN** the installed `gfh` is replaced by rename

##### Example: development install replaces the inode

- **GIVEN** `gfh` 1.0.0 installed and a build that produced 2.0.0
- **WHEN** the PostToolUse hook runs
- **THEN** the installed path runs 2.0.0 with a new inode and mode 0755, and a copy that fails is reported as a failure

---
### Requirement: The hooks carry the same command builder

The functions that read the latest version, compare two versions and build the command SHALL be byte-identical in the five SessionStart hooks, because each plugin is installed on its own and cannot load a file of another plugin.

#### Scenario: One copy is changed alone

- **WHEN** one of the functions differs between two hooks
- **THEN** the test suite fails

##### Example: five identical copies

- **GIVEN** the five hook files
- **WHEN** each of the three functions is extracted from each
- **THEN** its five texts are equal and not empty
