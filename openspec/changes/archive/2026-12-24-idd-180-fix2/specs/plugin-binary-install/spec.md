## MODIFIED Requirements

### Requirement: Install and update commands replace the binary by rename

An install or update command that a SessionStart hook prints SHALL download into a newly created file in the directory of the binary it updates, SHALL give that file mode 0755 whatever the umask or the mode of the old file, and SHALL rename it over that binary. It SHALL NOT write into the installed file and SHALL NOT remove it before the new file is complete. The hooks of `che-duckdb-mcp` and `che-zotero-mcp` SHALL update `~/bin/<asset>`, the copy their wrapper starts, also when they found the binary elsewhere; the other three hooks SHALL update the binary they found. This applies to the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-things-mcp`, `che-zotero-mcp` and `gifthub`. The command can be pasted into the shell of the user, so an alias for `rm` or `grep` there SHALL NOT change what it does.

#### Scenario: The printed command is run while an older version is installed

- **WHEN** a hook reports a newer release and the user runs the command it prints
- **THEN** the installed path holds the new version, is executable and has a new inode
- **AND** no temporary file remains

##### Example: update replaces the inode

- **GIVEN** a home directory whose path contains a space, version 1.0.0 installed, and release 2.0.0 with a published checksum
- **WHEN** the command printed by each of the five hooks runs under bash and under zsh
- **THEN** the installed path runs version 2.0.0, its inode differs from the one before, and the directory holds no other new file

##### Example: shell with aliases

- **GIVEN** version 1.0.0 installed, a release without a published checksum, and a shell in which `rm` and `grep` are aliases of a program that refuses its arguments
- **WHEN** the command printed by the `gifthub` hook runs under bash and under zsh, and gets the binary or a web page
- **THEN** the installed path runs version 2.0.0, or still version 1.0.0 with the same inode after the page, and no other file is left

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

### Requirement: The download is checked before it replaces the installed binary

A version is three numbers separated by dots, and its release is tagged `v<version>`. When the hook knows the latest version, the command SHALL download the asset from the release tagged `v<version>` and SHALL compare the SHA-256 of the download with the value published for that version before the rename. The hook SHALL read the value from the release's `<asset>.sha256` file, and otherwise from the digest the release page lists for that asset, without a call to `api.github.com`. When neither gives a value, the hook SHALL still print a command and SHALL state that the download is not checked. A command without a comparison SHALL refuse a file that does not begin like a program, in the way the wrappers do, because a network can answer every request with a page of its own. When the hook does not know the latest version, the command SHALL download the asset of the latest release without a comparison, and the hook SHALL state that the download is not checked.

`curl` reads the settings in `~/.curlrc` also for a hook and for the printed command, because they can hold a proxy. The settings `fail`, `fail-with-body`, `no-clobber`, `verbose` and `remote-time` there SHALL NOT change whether a hook finds the checksum, what its command installs or refuses, or which files the command leaves. What another setting there makes `curl` write to standard output, before or after the status, SHALL NOT be taken for a part of the status, and the command SHALL show it when the download fails, because it can hold the error of `curl`.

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

##### Example: settings that write to standard output

- **GIVEN** the real `curl`, version 1.0.0 installed, and a `~/.curlrc` with `dump-header`, `trace-ascii`, `stderr`, `cookie-jar` or `libcurl` set to `"-"`, or with `verbose` and `stderr = "-"`
- **WHEN** the command printed by the `che-apple-notes-mcp` hook runs under bash and under zsh, with an asset that is there, with one that answers 404, and with a server that cannot be reached
- **THEN** in the first case the installed path runs version 2.0.0 and no other file is left, and in the other two the exit status is not 0, the output contains `the download failed` and `HTTP 404` or `curl: (7)`, and version 1.0.0 is unchanged
