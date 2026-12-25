## MODIFIED Requirements

### Requirement: The download is checked before it replaces the installed binary

A version is three numbers separated by dots, and its release is tagged `v<version>`. When the hook knows the latest version, the command SHALL download the asset from the release tagged `v<version>` and SHALL compare the SHA-256 of the download with the value published for that version before the rename. The hook SHALL read the value from the release's `<asset>.sha256` file, and otherwise from the digest the release page lists for that asset, without a call to `api.github.com`. When neither gives a value, the hook SHALL still print a command and SHALL state that the download is not checked. A command without a comparison SHALL refuse a file that does not begin like a program, in the way the wrappers do, because a network can answer every request with a page of its own. When the hook does not know the latest version, the command SHALL download the asset of the latest release without a comparison, and the hook SHALL state that the download is not checked.

`curl` reads the settings in `~/.curlrc` also for a hook and for the printed command, because they can hold a proxy. The settings `fail`, `fail-with-body`, `no-clobber`, `verbose` and `remote-time` there SHALL NOT change whether a hook finds the checksum, what its command installs or refuses, or which files the command leaves. What a setting such as `dump-header` makes `curl` write to standard output SHALL NOT be taken for a part of the status.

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

- **GIVEN** the real `curl`, version 1.0.0 installed, and a `~/.curlrc` with `dump-header = "-"`, with `trace-ascii = "-"`, or with `verbose` and `stderr = "-"`
- **WHEN** the command printed by the `che-apple-notes-mcp` hook runs under bash and under zsh, with an asset that is there and with one that answers 404
- **THEN** the installed path runs version 2.0.0 and no other file is left, or the exit status is 1, the output is `the download failed: HTTP 404`, and version 1.0.0 is unchanged

### Requirement: The version lookup follows a transferred repository

Each of the five SessionStart hooks SHALL read the newest version from the redirect of `releases/latest` on `github.com`, SHALL follow every redirect, and SHALL accept only a tag of the form `v<version>` as the latest version; with any other tag it has no latest version. The hooks SHALL NOT send a request to `api.github.com`, whose allowance for callers without a login is shared by everyone behind one address. The lookup, and each request for a checksum, SHALL give up after 5 seconds, so that a slow server does not hold up the start of a session. When a hook finds an installed binary that reports its version, but no latest version, it SHALL print no update command; the hooks of `che-apple-notes-mcp`, `che-things-mcp` and `gifthub` SHALL then report the installed version, and those of `che-duckdb-mcp` and `che-zotero-mcp` SHALL say nothing about versions.

#### Scenario: The repository was renamed or transferred

- **WHEN** the first redirect changes only the repository name
- **THEN** the hook uses the version of the final redirect

##### Example: transferred repository

- **GIVEN** a first redirect to `https://github.com/New/repo/releases/latest` and a second one to `https://github.com/New/repo/releases/tag/v2.0.0`
- **WHEN** each of the five hooks runs with version 1.0.0 installed
- **THEN** it reports `1.0.0 → v2.0.0 available`

#### Scenario: Many sessions start behind one address

- **WHEN** a hook looks up a version and a checksum
- **THEN** every request goes to `github.com`

##### Example: no hook asks the API

- **GIVEN** version 1.0.0 installed, and a release with or without a `.sha256` file
- **WHEN** each of the five hooks runs
- **THEN** it sends at least one request, and the address of every request starts with `https://github.com/`

#### Scenario: The server is slow

- **WHEN** the redirect takes longer than 5 seconds
- **THEN** the hook prints no update command

##### Example: lookup takes 7 seconds

- **GIVEN** version 1.0.0 installed and a redirect that arrives after 7 seconds
- **WHEN** each of the five hooks runs
- **THEN** the output contains no command, and the hooks of `che-apple-notes-mcp`, `che-things-mcp` and `gifthub` report version 1.0.0

##### Example: requests of the hooks are limited

- **GIVEN** version 1.0.0 installed and a release without a `.sha256` file
- **WHEN** each of the five hooks prints its update command
- **THEN** the requests for the redirect, the `.sha256` file and the release page were made with a limit of 5 seconds each

#### Scenario: The redirect names a tag of another form

- **WHEN** the final redirect names a tag that is not `v` and three numbers separated by dots
- **THEN** the hook has no latest version

##### Example: redirect to a tag of another form

- **GIVEN** version 1.0.0 installed, and a redirect to the tag `v2.0.0-hotfix`, `v2.0.0.1` or `2.0.0`
- **WHEN** each of the five hooks runs
- **THEN** the output contains no command, and the hooks of `che-apple-notes-mcp`, `che-things-mcp` and `gifthub` report version 1.0.0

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
