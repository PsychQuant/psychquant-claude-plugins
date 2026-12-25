## ADDED Requirements

### Requirement: A first install by a hook gives the version that the wrapper wants

The hook of `che-things-mcp` installs a missing binary, and that of `che-apple-notes-mcp` prints a command for it, while the wrapper of the same plugin can start before or after that. The command of such a first install SHALL install the version that the wrapper names in its own text, and SHALL then write that version to the record that the wrapper reads, `~/bin/.<asset>.version`, so that the wrapper does not download the binary again. It SHALL write the record only after the binary was renamed to its place. When the hook cannot read the version that the wrapper names, the command SHALL install the latest release and SHALL NOT write a record. A command for an update SHALL NOT write a record, because the wrapper would then replace the newer version by the one it wants.

#### Scenario: A hook installs before the wrapper starts

- **WHEN** the binary is missing and the hook installs it, or the user runs the command it prints
- **THEN** the wrapper starts that binary without a request

##### Example: first install by a hook

- **GIVEN** home directories without the binary, one with a space and one with Chinese characters and a dollar sign in its path, the release that the wrapper names, and a newer one tagged `v99.0.0`
- **WHEN** the hook of `che-things-mcp` runs, or the command that the hook of `che-apple-notes-mcp` prints, and then the wrapper of the plugin
- **THEN** the hook asks for nothing of `v99.0.0`, the record holds the version that the wrapper names, `~/bin` holds only the binary and its record, and the wrapper runs that binary and sends no request

##### Example: first install by a hook fails

- **GIVEN** no binary, no record or one of version 0.0.1, and a download that answers 404, is cut off or does not match its checksum
- **WHEN** the hook of `che-things-mcp` runs, or the command that the hook of `che-apple-notes-mcp` prints
- **THEN** nothing is installed, no other file is left, and the record is as it was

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

### Requirement: The hooks carry the same command builder

The functions that read the latest version, compare two versions and build the command SHALL be byte-identical in the five SessionStart hooks, because each plugin is installed on its own and cannot load a file of another plugin. The same holds for the function that asks an installed program for its version in the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp`, and for the function that builds the command of a first install in the hooks of `che-apple-notes-mcp` and `che-things-mcp`.

#### Scenario: One copy is changed alone

- **WHEN** one of the functions differs between two hooks
- **THEN** the test suite fails

##### Example: five identical copies

- **GIVEN** the five hook files
- **WHEN** each of the three functions is extracted from each, and the function that asks for the version and the one for a first install from the hooks that have them
- **THEN** the texts of each function are equal and not empty

### Requirement: The wrappers download a release without the GitHub API

The wrappers of `agent-cacher`, `che-apple-notes-mcp`, `che-biblatex-mcp`, `che-duckdb-mcp`, `che-latex-mcp`, `che-pixel-mcp`, `che-svg-mcp`, `che-things-mcp`, `che-xcode-mcp` and `che-zotero-mcp` start `~/bin/<asset>` and keep the version they last installed in `~/bin/.<asset>.version`; `agent-cacher` installs the asset `cacher-mcp-arm64-macos` as `~/bin/cacher-mcp` with the record `~/bin/.cacher-mcp.version`, and its other program is the subject of a requirement below. Where an Example in this specification has each of the ten wrappers start, the program `cacher` is already in `~/.local/bin` for the wrapper of `agent-cacher`, so that the Example is about its server; the Examples of that requirement are about both programs. The plugins have version numbers of their own, so the wrappers SHALL name the wanted release of the binary in their own text and SHALL NOT use the version of the plugin. A wrapper SHALL install the wanted version when the binary is missing or when the recorded version differs from the wanted one, except in the case of a replaced plugin version below, and SHALL otherwise start the binary without a request. The wrappers of `agent-cacher` and `che-latex-mcp` also start a copy they find in `/usr/local/bin`, in `~/.local/bin` or in a source build, and SHALL then not install that program.

The wrapper SHALL download `releases/download/v<wanted version>/<asset>` from `github.com`. Only when the server answers that address with 404 SHALL it install the asset of the latest release. It SHALL find that release as the hooks do, through the redirect of `releases/latest` to a tag `v<version>`; without such a tag it SHALL download `releases/latest/download/<asset>`. It SHALL NOT send a request to `api.github.com`.

After an install the wrapper SHALL record the wanted version, also when it installed the latest release instead, so that it does not download the same file at every start. It SHALL name the release it installed. All messages of a wrapper SHALL go to standard error, because standard output carries the MCP protocol.

`curl` reads the settings in `~/.curlrc` also for a wrapper, because they can hold a proxy. The settings `fail`, `fail-with-body`, `no-clobber`, `verbose` and `remote-time` there SHALL NOT change which release a wrapper installs, whether it compares the checksum, or which files it leaves; and the reason of a failed download SHALL be the error of `curl` with them too.

#### Scenario: A wrapper needs a version that is not installed

- **WHEN** a wrapper starts without the binary, or with another recorded version than the wanted one and without `.orphaned_at` in the directory of its plugin
- **THEN** it installs the wanted version from the release address, records it and starts it

##### Example: all wrappers install and update

- **GIVEN** an empty home directory, or version 1.0.0 installed and recorded as 0.0.1
- **WHEN** each of the ten wrappers starts twice
- **THEN** the first start runs the new version, which has a new inode, mode 0755 and a matching record, no request went to `api.github.com`, and the second start sends no request

#### Scenario: The wanted version has no such file

- **WHEN** the server answers 404 for the wanted version
- **THEN** the wrapper installs the latest release and says so

##### Example: fall back to the latest release

- **GIVEN** a transferred repository whose latest release is tagged `v99.0.0` and which has no release of the wanted version
- **WHEN** each of the ten wrappers starts
- **THEN** it runs the asset it downloaded from `releases/download/v99.0.0`, the output names `v99.0.0` and the wanted version, and the record holds the wanted version

#### Scenario: The latest tag cannot be read

- **WHEN** the wanted version has no such file and the redirect names no tag of the form `v<version>`
- **THEN** the wrapper installs from `releases/latest/download` without a comparison

##### Example: latest release without a readable tag

- **GIVEN** no release of the wanted version, and a latest release tagged `2.0.0-hotfix`
- **WHEN** each of the ten wrappers starts
- **THEN** it runs the asset of `releases/latest/download`, and the output contains `the latest release` and `not checked`

#### Scenario: The plugin and its binary have different version numbers

- **WHEN** a wrapper names the release of its binary in its own text
- **THEN** it installs and records that release, whatever the version of the plugin is

##### Example: plugin version 9.9.9

- **GIVEN** a copy of each of the ten plugins whose `plugin.json` has version 9.9.9
- **WHEN** its wrapper starts, with an empty home directory and with version 1.0.0 installed
- **THEN** each installs and records the version in its own text

##### Example: wrapper without plugin.json

- **GIVEN** a copy of each of the ten plugins without a `plugin.json`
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

#### Scenario: The latex binary is installed elsewhere

- **WHEN** the wrapper of `che-latex-mcp` finds no `~/bin/che-latex-mcp` but a copy in another of its places
- **THEN** it starts that copy

##### Example: latex copy in a second directory

- **GIVEN** version 1.0.0 of `che-latex-mcp` in `~/.local/bin` only
- **WHEN** the wrapper starts
- **THEN** it runs version 1.0.0, sends no request and creates no `~/bin/che-latex-mcp`

#### Scenario: The user has settings for curl

- **WHEN** `~/.curlrc` holds one of the settings named above, or several of them
- **THEN** the wrapper installs, compares and reports as without them

##### Example: settings in curlrc

- **GIVEN** the real `curl`, an empty home directory with none of the settings, with each of the five, or with `fail-with-body`, `no-clobber`, `verbose` and `remote-time` together, and no release of the wanted version
- **WHEN** the wrapper of `che-svg-mcp` starts while the latest release has a matching checksum, while it has another checksum, and while no server answers
- **THEN** the first start runs the asset of the latest release as a checked download whose file time is recent, the second one refuses it, the third one names the error `curl: (7)`, and none leaves another file

### Requirement: A hook offers only a newer version

A hook SHALL print an update command only when the latest version is newer than the installed one, compared number by number, because `releases/latest` can name the release before the newest one for some minutes after a release, and because a user can have a build that is newer than the release. It SHALL read the installed version as the first text of three numbers separated by dots in the answer of the program, and SHALL give the program nothing of its own standard input when it asks `CheZoteroMCP` or `gfh`. An answer without such a text is no version. The hooks of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp` SHALL end a program that has not answered after 2 seconds, and the child processes it waits for, also when the caller of the hook ignores SIGALRM. They SHALL read the version also on a system without a `timeout` command, as macOS 26 and before are.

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

##### Example: child process and ignored alarm

- **GIVEN** the tools of the system without `timeout`, and an installed program that starts a child process of 40 seconds and waits for it
- **WHEN** the hooks of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp` run, with SIGALRM ignored and not ignored
- **THEN** each ends before the child process would, and the child process no longer runs

### Requirement: The wrapper of agent-cacher installs two programs

The plugin `agent-cacher` has two programs in one release, the command `cacher` and the server `cacher-mcp`. Its wrapper SHALL install, check, record and keep each of them as the requirements above say, on its own, so that a failed download of one changes nothing for the other. It SHALL start the server also when `cacher` could not be installed, because the server does not run it, and SHALL then print the reason. Only when no `cacher-mcp` is there SHALL it end with status 1.

The server SHALL NOT wait for `cacher`: the wrapper looks after `cacher-mcp` first, and then after `cacher` in the background, while the server runs. What it says about `cacher` SHALL still go to standard error, and nothing in the background SHALL hold or write to the standard output of the server. Only one session at a time SHALL look after `cacher` in the background; another one that starts meanwhile SHALL say so and leave it alone. Whatever ends the background install, `cacher` and its record SHALL be as they were or both new, the new file SHALL be removed when a signal that can be caught ends it, and the next session SHALL be able to install.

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

##### Example: session ends during the download

- **GIVEN** the wanted version of the server and version 1.0.0 of `cacher` installed, and a download of `cacher` that stops part-way
- **WHEN** SIGHUP, SIGTERM or SIGKILL reaches the process group of the wrapper, and a new session starts
- **THEN** `cacher` keeps its inode and record, a partial file is left only after SIGKILL, and the new session installs the wanted version
