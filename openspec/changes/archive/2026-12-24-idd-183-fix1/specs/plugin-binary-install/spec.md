## MODIFIED Requirements

### Requirement: The wrappers download a release without the GitHub API

The wrappers of `agent-cacher`, `che-apple-notes-mcp`, `che-biblatex-mcp`, `che-duckdb-mcp`, `che-latex-mcp`, `che-pixel-mcp`, `che-svg-mcp`, `che-things-mcp`, `che-xcode-mcp` and `che-zotero-mcp` start `~/bin/<asset>` and keep the version they last installed in `~/bin/.<asset>.version`; `agent-cacher` installs the asset `cacher-mcp-arm64-macos` as `~/bin/cacher-mcp` with the record `~/bin/.cacher-mcp.version`, and its other program is the subject of a requirement below. The wrappers of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp` want the version in the `plugin.json` of their plugin. The other seven plugins have version numbers of their own, so their wrappers SHALL name the wanted release of the binary in their own text and SHALL NOT use the version of the plugin. A wrapper SHALL install the wanted version when the binary is missing or when the recorded version differs from the wanted one, except in the case of a replaced plugin version below, and SHALL otherwise start the binary without a request. The wrappers of `agent-cacher` and `che-latex-mcp` also start a copy they find in `/usr/local/bin`, in `~/.local/bin` or in a source build, and SHALL then install nothing.

The wrapper SHALL download `releases/download/v<wanted version>/<asset>` from `github.com`. Only when the server answers that address with 404, or when the wrapper cannot read which version it wants, SHALL it install the asset of the latest release. It SHALL find that release as the hooks do, through the redirect of `releases/latest` to a tag `v<version>`; without such a tag it SHALL download `releases/latest/download/<asset>`. It SHALL NOT send a request to `api.github.com`.

After an install the wrapper SHALL record the wanted version, also when it installed the latest release instead, so that it does not download the same file at every start; it records `unknown` when it cannot read the wanted version. It SHALL name the release it installed. All messages of a wrapper SHALL go to standard error, because standard output carries the MCP protocol.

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

#### Scenario: The wrapper cannot read which version it needs

- **WHEN** a wrapper that wants the version in the `plugin.json` of its plugin cannot read it
- **THEN** the wrapper installs the latest release when the binary is missing, and starts the installed binary otherwise

##### Example: unreadable plugin version

- **GIVEN** a copy of the wrapper without a `plugin.json`, for the wrappers of `che-apple-notes-mcp`, `che-duckdb-mcp` and `che-things-mcp`
- **WHEN** it starts with an empty home directory, and with version 1.0.0 installed
- **THEN** the first start installs the latest release and records `unknown`, and the second one runs version 1.0.0 and sends no request

#### Scenario: The plugin and its binary have different version numbers

- **WHEN** a wrapper names the release of its binary in its own text
- **THEN** it installs and records that release, whatever the version of the plugin is

##### Example: plugin version 9.9.9

- **GIVEN** a copy of each of the ten plugins whose `plugin.json` has version 9.9.9
- **WHEN** its wrapper starts, with an empty home directory and with version 1.0.0 installed
- **THEN** the wrappers of `agent-cacher`, `che-biblatex-mcp`, `che-latex-mcp`, `che-pixel-mcp`, `che-svg-mcp`, `che-xcode-mcp` and `che-zotero-mcp` install and record the version in their own text, and the other three install and record 9.9.9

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

### Requirement: The wrapper of agent-cacher installs two programs

The plugin `agent-cacher` has two programs in one release, the command `cacher` and the server `cacher-mcp`. Its wrapper SHALL install, check, record and keep each of them as the requirements above say, on its own, so that a failed download of one changes nothing for the other. It SHALL start the server also when `cacher` could not be installed, because the server does not run it, and SHALL then print the reason. Only when no `cacher-mcp` is there SHALL it end with status 1.

#### Scenario: A plugin has two programs

- **WHEN** the wrapper of `agent-cacher` starts
- **THEN** it looks after both programs and starts the server

##### Example: both programs are installed and updated

- **GIVEN** an empty `~/bin`, or version 1.0.0 of both programs installed and recorded as 0.0.1
- **WHEN** the wrapper starts twice
- **THEN** the first start installs both with new inodes, records the wanted version for each and runs the new server, `~/bin` holds only the two programs and their records, and the second start sends no request

##### Example: neither program can be downloaded

- **GIVEN** both programs installed in version 1.0.0, one of them or none, and a name that cannot be resolved, a transfer that stops part-way, status 500, or a page in place of the file
- **WHEN** the wrapper starts
- **THEN** it names the reason for each program, the installed ones keep their inodes and records, it runs version 1.0.0 of the server when that is installed, and it ends with status 1 otherwise

##### Example: one program cannot be downloaded

- **GIVEN** version 1.0.0 of both programs installed, or neither, and a transfer that fails for one of the two only
- **WHEN** the wrapper starts
- **THEN** it installs and records the other one, names the reason for the one that failed and keeps its installed copy and record, and it starts the server that is installed then, or ends with status 1 when there is none

##### Example: old session with two programs

- **GIVEN** version 1.0.0 of both programs installed, or neither, and `.orphaned_at` in the directory of the plugin
- **WHEN** the wrapper starts
- **THEN** it runs version 1.0.0 of the server, sends no request and replaces neither program when they are installed, and otherwise installs both and runs the new server
