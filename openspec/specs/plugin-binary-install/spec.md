# plugin-binary-install Specification

## Purpose

Several plugins run a binary that is downloaded from a GitHub release into the user's home directory. This capability defines how such a binary is installed and replaced, so that an update never breaks the installed version.

## Requirements

### Requirement: Install and update commands replace the binary by rename

An install or update command that a SessionStart hook prints SHALL download into a newly created file in the directory of the binary it updates, SHALL give that file mode 0755 whatever the umask or the mode of the old file, and SHALL rename it over that binary. It SHALL NOT write into the installed file and SHALL NOT remove it before the new file is complete. The hooks of `che-duckdb-mcp` and `che-zotero-mcp` SHALL update `~/bin/<asset>`, the copy their wrapper starts, also when they found the binary elsewhere; the other three hooks SHALL update the binary they found. This applies to the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-things-mcp`, `che-zotero-mcp` and `gifthub`.

#### Scenario: The printed command is run while an older version is installed

- **WHEN** a hook reports a newer release and the user runs the command it prints
- **THEN** the installed path holds the new version, is executable and has a new inode
- **AND** no temporary file remains

##### Example: update replaces the inode

- **GIVEN** a home directory whose path contains a space, version 1.0.0 installed, and release 2.0.0 with a published checksum
- **WHEN** the command printed by each of the five hooks runs under bash and under zsh
- **THEN** the installed path runs version 2.0.0, its inode differs from the one before, and the directory holds no other new file

#### Scenario: The binary is not installed

- **WHEN** a hook that prints an install command finds no installed binary
- **THEN** the printed command creates the directory when it is missing and installs the release

##### Example: first install into a missing directory

- **GIVEN** an empty home directory and release 2.0.0
- **WHEN** the command printed by the `che-apple-notes-mcp` hook or the `gifthub` hook runs
- **THEN** the installed path runs version 2.0.0

#### Scenario: The path has characters outside ASCII

- **WHEN** the path of the binary contains characters that a shell or a text reader treats specially
- **THEN** the command consists of ASCII characters and still installs to that path after the hook's output was read as UTF-8 text

##### Example: home directory with a Chinese name

- **GIVEN** a home directory named `王小明 家`, a UTF-8 locale, and version 1.0.0 installed
- **WHEN** the command printed by each of the five hooks is read as text and runs under bash and under zsh
- **THEN** the command is ASCII and the installed path runs version 2.0.0

##### Example: random home directories

- **GIVEN** 30 home directory names drawn with a fixed seed from letters, spaces, quotes, `$`, backticks, `;`, `&`, `*`, backslashes, accented letters, Chinese characters and emoji
- **WHEN** the command printed by one of the five hooks is read as text and runs under bash or zsh
- **THEN** the command is ASCII, its exit status is 0, the installed path runs version 2.0.0, and nothing else was created

#### Scenario: The binary was found outside the directory of the wrapper

- **WHEN** the `che-duckdb-mcp` hook finds an outdated binary in another directory than `~/bin`
- **THEN** its command installs the new version in `~/bin`

##### Example: duckdb found in a second directory

- **GIVEN** version 1.0.0 of `CheDuckDBMCP` in `~/.local/bin` only, and umask 077
- **WHEN** the command printed by the `che-duckdb-mcp` hook runs
- **THEN** `~/bin/CheDuckDBMCP` runs version 2.0.0 with mode 0755

---
### Requirement: The download is checked before it replaces the installed binary

A version is three numbers separated by dots, and its release is tagged `v<version>`. When the hook knows the latest version, the command SHALL download the asset from the release tagged `v<version>` and SHALL compare the SHA-256 of the download with the value published for that version before the rename. The hook SHALL read the value from the release's `<asset>.sha256` file, and otherwise from the digest the release page lists for that asset, without a call to `api.github.com`. When neither gives a value, the hook SHALL still print a command and SHALL state that the download is not checked. When the hook does not know the latest version, or the latest tag has another form after its `v`, the command SHALL download the asset of the latest release without a comparison, and the hook SHALL state that the download is not checked.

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

#### Scenario: The latest tag has another form

- **WHEN** a hook reports a latest tag that has more than three numbers after its `v`
- **THEN** its command does not name that tag

##### Example: tags of another form

- **GIVEN** version 1.0.0 installed, and a latest release tagged `v2.0.0-hotfix` or `v2.0.0.1`
- **WHEN** the hooks of `che-duckdb-mcp` and `che-zotero-mcp` print an update command
- **THEN** the command downloads from `releases/latest/download`, and the hook says that the download is not checked

---
### Requirement: A failed download keeps the installed version and shows the reason

When the download fails, or a hang-up, an interrupt or a termination signal reaches the shell and `curl` during it, the command SHALL end with a non-zero status, SHALL leave the installed binary unchanged, and SHALL remove its temporary file. When a step fails, the command SHALL show the error of that step.

#### Scenario: The release file is not available

- **WHEN** the server answers with an error status
- **THEN** the installed binary still runs and the error is visible

##### Example: download answers 404

- **GIVEN** version 1.0.0 installed and a release whose asset answers 404
- **WHEN** the printed command runs
- **THEN** the exit status is not 0, the output contains the `curl` error, and the installed path still runs version 1.0.0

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
- **THEN** the first run shows the `curl` error on standard output, ends with status 0 and installs nothing, and the second run installs version 2.0.0

#### Scenario: Development install of gfh

- **WHEN** a release build of GiftHub succeeds
- **THEN** the installed `gfh` is replaced by rename

##### Example: development install replaces the inode

- **GIVEN** `gfh` 1.0.0 installed and a build that produced 2.0.0
- **WHEN** the PostToolUse hook runs
- **THEN** the installed path runs 2.0.0 with a new inode and mode 0755, and a copy that fails is reported as a failure

---
### Requirement: The hooks carry the same command builder

The function that builds the command SHALL be byte-identical in the five SessionStart hooks, because each plugin is installed on its own and cannot load a file of another plugin.

#### Scenario: One copy is changed alone

- **WHEN** the function differs between two hooks
- **THEN** the test suite fails

##### Example: five identical copies

- **GIVEN** the five hook files
- **WHEN** the function is extracted from each
- **THEN** all five texts are equal and not empty

---
### Requirement: The version lookup follows a transferred repository

A hook that reads the newest version from the redirect of `releases/latest` SHALL follow every redirect and SHALL accept only a tag of the form `v<version>` as the latest version; with any other tag it has no latest version. That lookup, and each request for a checksum in any of the five hooks, SHALL give up after 5 seconds, so that a slow server does not hold up the start of a session. When such a hook finds an installed binary but no latest version, it SHALL report the installed version without an update command.

#### Scenario: The repository was renamed or transferred

- **WHEN** the first redirect changes only the repository name
- **THEN** the hook uses the version of the final redirect

##### Example: transferred repository

- **GIVEN** a first redirect to `https://github.com/New/repo/releases/latest` and a second one to `https://github.com/New/repo/releases/tag/v2.0.0`
- **WHEN** the `che-things-mcp` hook runs with version 1.0.0 installed
- **THEN** it reports `v1.0.0 → v2.0.0`

#### Scenario: The server is slow

- **WHEN** the redirect takes longer than 5 seconds
- **THEN** the hook reports the installed version and prints no update command

##### Example: lookup takes 7 seconds

- **GIVEN** version 1.0.0 installed and a redirect that arrives after 7 seconds
- **WHEN** the `che-apple-notes-mcp` hook or the `che-things-mcp` hook runs
- **THEN** the output contains `v1.0.0 installed` and no `Update:` line

##### Example: checksum requests are limited

- **GIVEN** version 1.0.0 installed and a release without a `.sha256` file
- **WHEN** each of the five hooks prints its update command
- **THEN** each request for the `.sha256` file and for the release page was made with a limit of 5 seconds

#### Scenario: The redirect names a tag of another form

- **WHEN** the final redirect names a tag that is not `v` and three numbers separated by dots
- **THEN** the hook has no latest version

##### Example: redirect to a tag of another form

- **GIVEN** version 1.0.0 installed, and a redirect to the tag `v2.0.0-hotfix`, `v2.0.0.1` or `2.0.0`
- **WHEN** the `che-apple-notes-mcp` hook or the `che-things-mcp` hook runs
- **THEN** the output contains `v1.0.0 installed` and no `Update:` line
