# plugin-binary-install Specification

## Purpose

Several plugins run a binary that is downloaded from a GitHub release into the user's home directory. This capability defines how such a binary is installed and replaced, so that an update never breaks the installed version.

## Requirements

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

- **GIVEN** an empty home directory and a release whose program reports version 2.0.0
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

A version is three numbers separated by dots, and its release is tagged `v<version>`. When the hook knows the latest version, the command SHALL download the asset from the release tagged `v<version>` and SHALL compare the SHA-256 of the download with the value published for that version before the rename. The hook SHALL read the value from the release's `<asset>.sha256` file, and otherwise from the digest the release page lists for that asset, without a call to `api.github.com`. When neither gives a value, the hook SHALL still print a command and SHALL state that the download is not checked. A command without a comparison SHALL refuse a file that does not begin like a program, in the way the wrappers do, because a network can answer every request with a page of its own. When the hook does not know the latest version, the command SHALL download the asset of the latest release without a comparison, and the hook SHALL state that the download is not checked. For a first install by the hooks of `che-apple-notes-mcp` and `che-things-mcp`, the version that the wrapper of the plugin names takes the place of the latest version in this paragraph.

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

- **WHEN** a hook that prints an install command cannot read the version to install
- **THEN** the command downloads from `releases/latest/download`, and the hook says that the download is not checked

##### Example: version lookup fails before a first install

- **GIVEN** an empty home directory, a version lookup that answers an error, and a release that publishes a checksum
- **WHEN** the `che-apple-notes-mcp` hook, in a copy of the plugin without its wrapper, or the `gifthub` hook runs and its command is executed
- **THEN** the output contains `releases/latest/download` and `not checked`, the installed path runs version 2.0.0, and no other file is there

#### Scenario: A page comes in place of an unchecked download

- **WHEN** a command without a comparison gets status 200 and a text that is not the file
- **THEN** it refuses the file and says so

##### Example: page for a printed command

- **GIVEN** version 1.0.0 installed, a release without a published checksum, and a network that answers with an HTML page, with a text, with a text that has `#!` after its first character, or with nothing when the command runs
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

- **GIVEN** version 1.0.0 installed, a release with or without a published checksum, and a server that answers with status 200 and sends the first third of the file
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

The automatic install in the `che-things-mcp` hook SHALL run the command of a first install, which takes the steps of the update command. When it fails, the hook SHALL print the reason on standard output and SHALL end with status 0, because Claude Code passes on the output of a SessionStart hook only with that status. After the install the hook registers the binary with Claude Code when `claude mcp list` does not name it. It SHALL report the registration only when `claude mcp add` succeeded, after what `claude` said; otherwise it SHALL print that the binary is not registered, with what `claude` said or, when it said nothing, its exit status, and the command to register it by hand. The development install in the `gifthub` PostToolUse hook SHALL copy the build to a new file with mode 0755 and rename it over the installed path, and SHALL report success only when both steps succeeded.

#### Scenario: Automatic install of che-things-mcp

- **WHEN** the hook finds no installed `CheThingsMCP`
- **THEN** it installs the release, or shows why it could not

##### Example: automatic install succeeds and fails visibly

- **GIVEN** an empty home directory
- **WHEN** the hook runs once with an asset that answers 404 and then once with the release available, whose program reports version 2.0.0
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

---
### Requirement: The hooks carry the same command builder

The functions that read the latest version, compare two versions, ask an installed program for its version and build the command SHALL be byte-identical in the five SessionStart hooks, because each plugin is installed on its own and cannot load a file of another plugin. The same holds for the function that builds the command of a first install in the hooks of `che-apple-notes-mcp` and `che-things-mcp`.

#### Scenario: One copy is changed alone

- **WHEN** one of the functions differs between two hooks
- **THEN** the test suite fails

##### Example: five identical copies

- **GIVEN** the five hook files
- **WHEN** each of the four functions is extracted from each, and the one for a first install from the two hooks that have it
- **THEN** the texts of each function are equal and not empty

---
### Requirement: The version lookup follows a transferred repository

Each of the five SessionStart hooks SHALL read the newest version from the redirect of `releases/latest` on `github.com`, SHALL follow every redirect, and SHALL accept only an address of the form `https://github.com/<owner>/<repository>/releases/tag/v<version>` as the answer; with a tag of another form, or an address on another site, it has no latest version. Any owner and any repository name SHALL count, because GitHub answers with the present ones after a rename or a transfer. The hooks SHALL NOT send a request to `api.github.com`, whose allowance for callers without a login is shared by everyone behind one address. The lookup, and each request for a checksum, SHALL give up after 5 seconds, so that a slow server does not hold up the start of a session. When a hook finds an installed binary that reports its version, but no latest version, it SHALL print no update command; the hooks of `che-apple-notes-mcp`, `che-things-mcp` and `gifthub` SHALL then report the installed version, and those of `che-duckdb-mcp` and `che-zotero-mcp` SHALL say nothing about versions.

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

#### Scenario: The redirect leads to another site

- **WHEN** the final redirect leads to an address that only ends like a release on github.com
- **THEN** the hook has no latest version

##### Example: redirect to a tag on another site

- **GIVEN** version 1.0.0 installed, and a final redirect to `/New/repo/releases/tag/v2.0.0` on `https://login.example`, on `https://github.com.login.example` or on `http://github.com`, or to `https://login.example/?from=https://github.com/New/repo/releases/tag/v2.0.0`
- **WHEN** each of the five hooks runs
- **THEN** the output contains no command, and the hooks of `che-apple-notes-mcp`, `che-things-mcp` and `gifthub` report version 1.0.0

---
### Requirement: The wrappers download a release without the GitHub API

The wrappers of `agent-cacher`, `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-pixel-mcp`, `che-svg-mcp`, `che-things-mcp`, `che-xcode-mcp` and `che-zotero-mcp` start `~/bin/<asset>` and keep the version they last installed in `~/bin/.<asset>.version`; `agent-cacher` installs the asset `cacher-mcp-arm64-macos` as `~/bin/cacher-mcp` with the record `~/bin/.cacher-mcp.version`, and its other program is the subject of a requirement below. Where an Example in this specification has each of the eight wrappers start, the program `cacher` is already in `~/.local/bin` for the wrapper of `agent-cacher`, so that the Example is about its server; the Examples of that requirement are about both programs. For the same reason `~/bin` already has an `mlx.metallib` for the wrapper of `che-zotero-mcp`, and what such an Example says about the files in `~/bin` leaves that file out; the requirement about it is below. The plugins have version numbers of their own, so the wrappers SHALL name the wanted release of the binary in their own text and SHALL NOT use the version of the plugin. A wrapper SHALL install the wanted version when the binary is missing or when the recorded version differs from the wanted one, except in the case of a replaced plugin version below, and SHALL otherwise start the binary without a request, except for the second file of `che-zotero-mcp` below. The wrapper of `agent-cacher` also starts a copy it finds in `/usr/local/bin`, in `~/.local/bin` or in a source build, and SHALL then not install that program.

The wrapper SHALL download `releases/download/v<wanted version>/<asset>` from `github.com`. Only when the server answers that address with 404 SHALL it install the asset of the latest release. It SHALL find that release as the hooks do, through the redirect of `releases/latest` to the address of a tag `v<version>` on `https://github.com`, under any owner and repository name; without such an address it SHALL download `releases/latest/download/<asset>`. It SHALL NOT send a request to `api.github.com`.

After an install the wrapper SHALL record the wanted version, also when it installed the latest release instead, so that it does not download the same file at every start. It SHALL name the release it installed. All messages of a wrapper SHALL go to standard error, because standard output carries the MCP protocol.

`curl` reads the settings in `~/.curlrc` also for a wrapper, because they can hold a proxy. The settings `fail`, `fail-with-body`, `no-clobber`, `verbose` and `remote-time` there SHALL NOT change which release a wrapper installs, whether it compares the checksum, or which files it leaves; and the reason of a failed download SHALL be the error of `curl` with them too.

#### Scenario: A wrapper needs a version that is not installed

- **WHEN** a wrapper starts without the binary, or with another recorded version than the wanted one and without `.orphaned_at` in the directory of its plugin
- **THEN** it installs the wanted version from the release address, records it and starts it

##### Example: all wrappers install and update

- **GIVEN** an empty home directory, or version 1.0.0 installed and recorded as 0.0.1
- **WHEN** each of the eight wrappers starts twice
- **THEN** the first start runs the new version, which has a new inode, mode 0755 and a matching record, no request went to `api.github.com`, and the second start sends no request

#### Scenario: The wanted version has no such file

- **WHEN** the server answers 404 for the wanted version
- **THEN** the wrapper installs the latest release and says so

##### Example: fall back to the latest release

- **GIVEN** a transferred repository whose latest release is tagged `v99.0.0` and which has no release of the wanted version
- **WHEN** each of the eight wrappers starts
- **THEN** it runs the asset it downloaded from `releases/download/v99.0.0`, the output names `v99.0.0` and the wanted version, and the record holds the wanted version

#### Scenario: The latest tag cannot be read

- **WHEN** the wanted version has no such file and the redirect names no tag of the form `v<version>` on `https://github.com`
- **THEN** the wrapper installs from `releases/latest/download` without a comparison

##### Example: latest release without a readable tag

- **GIVEN** no release of the wanted version, and a latest release tagged `2.0.0-hotfix`
- **WHEN** each of the eight wrappers starts
- **THEN** it runs the asset of `releases/latest/download`, and the output contains `the latest release` and `not checked`

##### Example: latest release on another site

- **GIVEN** version 1.0.0 installed, no release of the wanted version, and a redirect of `releases/latest` to the tag `v99.0.0` at each of the four addresses of the Example "redirect to a tag on another site"
- **WHEN** each of the eight wrappers starts
- **THEN** it runs the asset of `releases/latest/download`, the output contains `the latest release` and `not checked`, and it does not name `99.0.0`

#### Scenario: The plugin and its binary have different version numbers

- **WHEN** a wrapper names the release of its binary in its own text
- **THEN** it installs and records that release, whatever the version of the plugin is

##### Example: plugin version 9.9.9

- **GIVEN** a copy of each of the eight plugins whose `plugin.json` has version 9.9.9
- **WHEN** its wrapper starts, with an empty home directory and with version 1.0.0 installed
- **THEN** each installs and records the version in its own text

##### Example: wrapper without plugin.json

- **GIVEN** a copy of each of the eight plugins without a `plugin.json`
- **WHEN** its wrapper starts, with an empty home directory and with version 1.0.0 installed
- **THEN** each installs and records the version in its own text, and runs the new version

##### Example: record of a version without a release

- **GIVEN** version 1.0.0 installed and recorded as 9.9.9, a number that the plugin had and no release has
- **WHEN** the wrapper starts, first without a network and then with one
- **THEN** the first start runs version 1.0.0 and keeps the record, and the second installs the wanted version and records it

#### Scenario: The files of a release are behind a redirect

- **WHEN** the server answers the address of the binary, of its `.sha256` file or of the release page with a redirect, as GitHub does for a file
- **THEN** the wrapper follows it

##### Example: real curl follows each redirect

- **GIVEN** the real `curl`, an empty home directory, and a server that answers each of the three addresses with a redirect first, with a checksum that matches or not, published in a `.sha256` file or only on the release page
- **WHEN** the wrapper of `che-svg-mcp` starts
- **THEN** it installs a checked download when the checksum matches, and refuses the download otherwise

#### Scenario: The user has settings for curl

- **WHEN** `~/.curlrc` holds one of the settings named above, or several of them
- **THEN** the wrapper installs, compares and reports as without them

##### Example: settings in curlrc

- **GIVEN** the real `curl`, an empty home directory with none of the settings, with each of the five, or with `fail-with-body`, `no-clobber`, `verbose` and `remote-time` together, and no release of the wanted version
- **WHEN** the wrapper of `che-svg-mcp` starts while the latest release has a matching checksum, while it has another checksum, and while no server answers
- **THEN** the first start runs the asset of the latest release as a checked download whose file time is recent, the second one refuses it, the third one names the error `curl: (7)`, and none leaves another file

---
### Requirement: A wrapper checks its download and replaces the binary by rename

A wrapper SHALL download into a new file next to the binary, SHALL give it mode 0755 and SHALL rename it over the binary. It SHALL refuse a file that does not begin like a program, that is with the bytes of a Mach-O file (`ca fe ba be` or `cf fa ed fe`) or with `#!`, because a network can answer every request with a page of its own, and then no checksum can be read either. When the version of the downloaded release is known, the wrapper SHALL compare the SHA-256 of the file with the value that the release publishes, read as the hooks read it: from the `<asset>.sha256` file, and otherwise from the digest on the release page. When it cannot compute the SHA-256 of the file, it SHALL refuse the download. When it can read no published value, or does not know the version, it SHALL install the file and SHALL state that it was not checked. A wrapper that is killed during a download can leave its new file behind; the next install SHALL remove such files once they are older than one hour, also when `~/bin` is a symbolic link, and SHALL leave younger ones, which can belong to another session.

#### Scenario: A wrapper gets another file than the published one

- **WHEN** the SHA-256 of the download differs from the published value
- **THEN** the wrapper does not install it

##### Example: wrong content is refused by a wrapper

- **GIVEN** a published checksum that belongs to other content
- **WHEN** each of the eight wrappers starts, with an empty home directory and with version 1.0.0 installed
- **THEN** the output says that the download does not match, an installed version 1.0.0 still runs with the same inode, and nothing is installed otherwise

#### Scenario: The checksum of a wrapper download is only on the release page

- **WHEN** the release has no `<asset>.sha256` file
- **THEN** the wrapper compares with the digest that the release page lists for its asset

##### Example: wrapper reads the digest from the release page

- **GIVEN** a release page that lists another asset with its digest first, then the asset with a matching or with another digest
- **WHEN** each of the eight wrappers starts
- **THEN** the matching one is installed as a checked download, and the other one is refused

#### Scenario: A wrapper cannot check its download

- **WHEN** neither the `<asset>.sha256` file nor the release page gives a value
- **THEN** the wrapper installs the file and says that it was not checked

##### Example: unchecked wrapper download is announced

- **GIVEN** a release without a `.sha256` file whose page cannot be read
- **WHEN** each of the eight wrappers starts
- **THEN** it runs the new version, and the output contains `not checked`

#### Scenario: The network answers with a page of its own

- **WHEN** every request is answered with status 200 and a text that is not the file
- **THEN** the wrapper does not install it, says that it is not a program, and tries again at its next start

##### Example: page in place of the binary

- **GIVEN** a network that answers every request with an HTML page, an HTML page that begins with blank space, a JSON text, a single `#`, a text that has `#!` after its first character, or an empty text, each with status 200
- **WHEN** each of the eight wrappers starts, with an empty home directory and with version 1.0.0 installed, and starts again on another network
- **THEN** the output contains `not a program`, an installed version 1.0.0 still runs with the same inode and record, nothing is installed otherwise, and the second start installs the wanted version

##### Example: page for the real curl

- **GIVEN** the real `curl`, an empty home directory, and a server that answers every request with an HTML page and status 200, or only the address of the binary in the latest release
- **WHEN** the wrapper of `che-svg-mcp` starts
- **THEN** the output contains `not a program`, and it leaves no file

#### Scenario: The release is a Mach-O file

- **WHEN** the download begins with the bytes of a Mach-O file
- **THEN** the wrapper takes it for a program

##### Example: both kinds of Mach-O file are installed

- **GIVEN** a release that begins with `ca fe ba be`, as a file for several processors, or with `cf fa ed fe`, as a file for one
- **WHEN** each of the eight wrappers starts, with an empty home directory and with version 1.0.0 installed
- **THEN** the installed binary has the content of the release, and the record holds the wanted version

#### Scenario: An earlier wrapper was killed

- **WHEN** partial files of earlier downloads are in the directory
- **THEN** the wrapper removes those older than one hour

##### Example: leftovers are removed

- **GIVEN** two partial files, one written two hours ago and one just now, in `~/bin` or in the directory that `~/bin` links to
- **WHEN** each of the eight wrappers installs its binary
- **THEN** only the older file is gone

#### Scenario: A wrapper cannot compute a checksum

- **WHEN** a checksum is published but the wrapper cannot compute that of its download
- **THEN** it does not install the file, and says so instead of reporting a mismatch

##### Example: shasum does not run

- **GIVEN** a `shasum` that ends with an error
- **WHEN** each of the eight wrappers starts, with an empty home directory and with version 1.0.0 installed
- **THEN** the output contains `could not be computed` and not `does not match`, and an installed version 1.0.0 still runs with the same inode

#### Scenario: The path of the binary has special characters

- **WHEN** the home directory has a name with characters that a shell or a tool treats specially
- **THEN** the wrapper installs, checks and starts the binary there

##### Example: unusual home directories

- **GIVEN** empty home directories whose names contain Chinese characters and a space, a backslash, a quote, a dollar sign with a backtick and a semicolon, or a leading dash with an asterisk, with `cacher` in `~/.local/bin` for the wrapper of `agent-cacher`
- **WHEN** each of the eight wrappers starts
- **THEN** it runs the new version as a checked download, and `~/bin` holds only the binary and its record

---
### Requirement: A wrapper whose download fails keeps the installed binary and names the reason

When a download fails, the wrapper SHALL leave an installed binary and its record unchanged, SHALL print a warning with the reason and SHALL start that binary; the next start tries again. An installed binary is one that is there when the download has failed, so a copy that another session installed during the download counts. Without an installed binary it SHALL print the reason and where to install by hand, and SHALL end with status 1. In both cases it SHALL remove its new file. The reason SHALL tell these cases apart: GitHub refused the request with status 403 or 429, as it does after too many requests; the release has no such file, status 404; another status; the first line of the error of `curl` when no complete answer came; a download that is not a program; a checksum that does not match; and a checksum that cannot be computed.

A wrapper SHALL give up a download that has no connection after 10 seconds or is not complete after 300 seconds, and each request for a version or a checksum after 10 seconds, so that an installed binary still starts when the network does not answer.

#### Scenario: A wrapper cannot download

- **WHEN** the server refuses the request, does not have the file, or cannot be reached, or the connection ends early
- **THEN** the wrapper names that reason, and starts the installed binary when there is one

##### Example: each reason is shown

- **GIVEN** a server that answers 403, 429, 404 or 500, a name that cannot be resolved, a certificate that `curl` refuses with several lines of text, or a transfer that stops after a third of the file, with or without a published checksum
- **WHEN** each of the eight wrappers starts, with an empty home directory and with version 1.0.0 installed
- **THEN** the line with the warning or the error names the status or contains the error of `curl`, version 1.0.0 still runs with the same inode and record or the exit status is 1, no other file is left, and the latest release was tried only after status 404

#### Scenario: The server of a wrapper download is slow

- **WHEN** a wrapper sends its requests
- **THEN** each of them has a time limit

##### Example: requests of the wrappers are limited

- **GIVEN** no release of the wanted version and no `.sha256` file, with `cacher` in `~/.local/bin` for the wrapper of `agent-cacher`
- **WHEN** each of the eight wrappers starts
- **THEN** both downloads were made with limits of 10 seconds for the connection and 300 seconds in all, and the requests for the redirect, the `.sha256` file and the release page with a limit of 10 seconds each

#### Scenario: Another session installs the binary during the download

- **WHEN** a first download fails and the binary is there by then
- **THEN** the wrapper starts it

##### Example: start the copy of the other session

- **GIVEN** an empty `~/bin`, and a download that ends early after another session has installed the binary
- **WHEN** each of the eight wrappers starts
- **THEN** it prints the warning and runs the binary of the other session

---
### Requirement: The wrappers carry the same install functions

The functions that look up, download, check and install a release SHALL be byte-identical in the eight wrappers, because each plugin is installed on its own and cannot load a file of another plugin.

#### Scenario: One wrapper is changed alone

- **WHEN** the functions differ between two wrappers
- **THEN** the test suite fails

##### Example: eight identical copies

- **GIVEN** the eight wrapper files
- **WHEN** the functions are extracted from each
- **THEN** all eight texts are equal and not empty

---
### Requirement: A wrapper of a replaced plugin version leaves the installed binary as it is

All sessions of a user share `~/bin/<asset>`. A session that was open while its plugin was updated keeps running the wrapper of the version it started with. Claude Code writes a file `.orphaned_at` into the directory of a plugin version that an update, a rollback or an uninstall replaced, and removes it when that version is installed again. A wrapper whose plugin directory holds that file SHALL start an installed binary without a request, also when the recorded version differs from the one it wants, and SHALL then say on standard error that its copy of the plugin is no longer the installed one, which version is recorded and which one it wants. It SHALL install its version only when the binary is missing. Without that file a wrapper SHALL install its version also when the recorded one is newer, so that a user who goes back to an older version of the plugin gets the older binary.

#### Scenario: A session is older than the installed plugin

- **WHEN** the directory of the plugin holds `.orphaned_at`
- **THEN** the wrapper does not replace an installed binary

##### Example: old session after an update or a rollback

- **GIVEN** version 1.0.0 installed and recorded as 99.0.0, as after an update, or as 0.0.1, as after a rollback, and `.orphaned_at` in the directory of the plugin
- **WHEN** each of the eight wrappers starts, and starts again after `.orphaned_at` was removed
- **THEN** the first start runs version 1.0.0 with the same inode and record, says that its plugin is no longer the installed one, names both versions and sends no request, and the second start installs and records the wanted version

##### Example: old session without a binary

- **GIVEN** an empty home directory and `.orphaned_at` in the directory of the plugin
- **WHEN** each of the eight wrappers starts
- **THEN** it installs, records and runs the version it wants

---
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

---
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

---
### Requirement: A first install by a hook gives the version that the wrapper wants

The hook of `che-things-mcp` installs a missing binary, and that of `che-apple-notes-mcp` prints a command for it, while the wrapper of the same plugin can start before or after that. The command of such a first install SHALL install the version that the wrapper names in its own text, and SHALL then write that version to the record that the wrapper reads, `~/bin/.<asset>.version`, so that the wrapper does not download the binary again. It SHALL write the record only after the binary was renamed to its place, and also in a shell in which `>` does not write into an existing file. A record that cannot be written SHALL NOT make the install a failure. When the hook cannot read the version that the wrapper names, the command SHALL install the latest release and SHALL NOT write a record. A command for an update SHALL NOT write a record, because the wrapper would then replace the newer version by the one it wants.

#### Scenario: A hook installs before the wrapper starts

- **WHEN** the binary is missing and the hook installs it, or the user runs the command it prints
- **THEN** the wrapper starts that binary without a request

##### Example: first install by a hook

- **GIVEN** home directories without the binary, one with a space and one with Chinese characters and a dollar sign in its path, the release that the wrapper names, and a newer one tagged `v99.0.0`
- **WHEN** the hook of `che-things-mcp` runs, or the command that the hook of `che-apple-notes-mcp` prints, and then the wrapper of the plugin
- **THEN** the hook asks for nothing of `v99.0.0`, the record holds the version that the wrapper names, `~/bin` holds only the binary and its record, and the wrapper runs that binary and sends no request

##### Example: record of an earlier install

- **GIVEN** no binary, and a record of version 0.0.1 that can be written or not
- **WHEN** the hook of `che-things-mcp` runs, or the command that the hook of `che-apple-notes-mcp` prints runs under bash and under zsh, with and without `noclobber`
- **THEN** the binary is installed, the command or the hook reports success, and the record holds the version that the wrapper names when it can be written

##### Example: first install by a hook fails

- **GIVEN** no binary, no record or one of version 0.0.1, and a download that answers 404, is cut off or does not match its checksum
- **WHEN** the hook of `che-things-mcp` runs, or the command that the hook of `che-apple-notes-mcp` prints
- **THEN** nothing is installed, no other file is left, and the record is as it was

---
### Requirement: The wrapper of che-zotero-mcp installs the GPU code when it is missing

The server of `che-zotero-mcp` needs `~/bin/mlx.metallib` for semantic search. Without it, `zotero_build_index` and `zotero_semantic_search` return an error; versions before 1.19.0 end. Other programs use a file of that name in the same directory, so the wrapper SHALL only add it: when a file or a link with that name is there, also a link that leads nowhere, the wrapper SHALL leave it as it is and SHALL NOT send a request for it. When there is none, the wrapper SHALL download `releases/download/v<wanted version>/mlx.metallib` into a new file, SHALL compare its SHA-256 with the one that the wrapper names in its own text, and SHALL then give it the name in one step that fails when something has that name already, so that what another program put there meanwhile stays, whenever that was; on a volume without hard links there is no such step, and the file is then not installed. It SHALL say which of the two happened. It SHALL NOT take the file from another release, because the checksum belongs to the wanted one.

The server SHALL start also when the file could not be installed: the wrapper SHALL end that download after 20 seconds, also when `~/.curlrc` asks for another limit or for retries, and SHALL say on standard error that the file is missing, why, and what does not work without it. It SHALL leave no other file, except where the system does not let it remove one; each start of the server SHALL remove such a file, or one of a wrapper that was killed, when it is older than an hour. The next start SHALL try again. A wrapper of a replaced plugin version SHALL NOT download the file.

#### Scenario: The server needs a second file

- **WHEN** the wrapper of `che-zotero-mcp` starts
- **THEN** `~/bin/mlx.metallib` is there before the server runs, unless it could not be downloaded

##### Example: file that is missing

- **GIVEN** `~/bin` without `mlx.metallib`, and no server, version 1.0.0 recorded as 1.17.2, or the wanted version
- **WHEN** the wrapper starts twice
- **THEN** the first start asks once for the file of the wanted release, with a limit of 20 seconds, installs it, says so, leaves no other file and runs the wanted server, and the second start sends no request

##### Example: file that is there

- **GIVEN** `~/bin/mlx.metallib` as a file of another program, a link to one or a link that leads nowhere, and no server, version 1.0.0 recorded as 1.17.2, or the wanted version
- **WHEN** the wrapper starts
- **THEN** it runs the wanted server, sends no request for the file, and the file or link has the same inode, time and content

##### Example: file that cannot be installed

- **GIVEN** the wanted version of the server installed, no `mlx.metallib`, and a name that cannot be resolved, status 404, a page in place of the file, a transfer that stops part-way, a file with another checksum, or a system without `shasum`
- **WHEN** the wrapper starts, and starts again when the file can be downloaded
- **THEN** the first start names the reason and semantic search on standard error, leaves no new file and runs the server, and the second start installs the file

##### Example: directory that cannot be written

- **GIVEN** the wanted version of the server installed, no `mlx.metallib`, and `~/bin` in which nothing can be written, from the start or after the download
- **WHEN** the wrapper starts
- **THEN** it says so and runs the server, and there is no `mlx.metallib`

##### Example: file put there during the download

- **GIVEN** the wanted version of the server installed, and another program that makes `~/bin/mlx.metallib` while the wrapper downloads: a file, a link that leads nowhere or a directory
- **WHEN** the wrapper starts
- **THEN** what the other program made stays as it is, no other file is left, the wrapper says that it did not install its own, and the server runs

##### Example: file put there at the last moment

- **GIVEN** the wanted version of the server installed, and another program that makes `~/bin/mlx.metallib`, a file or a directory, after the wrapper looked for it and before the wrapper puts its own there
- **WHEN** the wrapper starts
- **THEN** what the other program made stays as it is, no other file is left, and the server runs

##### Example: file left by an interrupted download

- **GIVEN** two temporary files of earlier downloads in `~/bin`, one two hours old and one new, with and without an `mlx.metallib`
- **WHEN** the wrapper starts
- **THEN** it removes the old one and leaves the new one, which another session can be writing

##### Example: slow or repeated download

- **GIVEN** the wanted version of the server installed and no `mlx.metallib`
- **WHEN** the wrapper starts
- **THEN** the last limits on the command line of `curl` are 5 seconds to connect, 20 seconds in all and no retry

##### Example: old session without the file

- **GIVEN** version 1.0.0 of the server recorded as 1.17.2, no `mlx.metallib`, and `.orphaned_at` in the directory of the plugin
- **WHEN** the wrapper starts
- **THEN** it runs version 1.0.0, sends no request and adds no file
