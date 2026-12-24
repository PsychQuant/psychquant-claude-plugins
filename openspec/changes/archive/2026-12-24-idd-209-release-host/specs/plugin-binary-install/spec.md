## MODIFIED Requirements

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

The wrappers of `agent-cacher`, `che-apple-notes-mcp`, `che-biblatex-mcp`, `che-duckdb-mcp`, `che-latex-mcp`, `che-pixel-mcp`, `che-svg-mcp`, `che-things-mcp`, `che-xcode-mcp` and `che-zotero-mcp` start `~/bin/<asset>` and keep the version they last installed in `~/bin/.<asset>.version`; `agent-cacher` installs the asset `cacher-mcp-arm64-macos` as `~/bin/cacher-mcp` with the record `~/bin/.cacher-mcp.version`, and its other program is the subject of a requirement below. Where an Example in this specification has each of the ten wrappers start, the program `cacher` is already in `~/.local/bin` for the wrapper of `agent-cacher`, so that the Example is about its server; the Examples of that requirement are about both programs. The plugins have version numbers of their own, so the wrappers SHALL name the wanted release of the binary in their own text and SHALL NOT use the version of the plugin. A wrapper SHALL install the wanted version when the binary is missing or when the recorded version differs from the wanted one, except in the case of a replaced plugin version below, and SHALL otherwise start the binary without a request. The wrappers of `agent-cacher` and `che-latex-mcp` also start a copy they find in `/usr/local/bin`, in `~/.local/bin` or in a source build, and SHALL then not install that program.

The wrapper SHALL download `releases/download/v<wanted version>/<asset>` from `github.com`. Only when the server answers that address with 404 SHALL it install the asset of the latest release. It SHALL find that release as the hooks do, through the redirect of `releases/latest` to the address of a tag `v<version>` on `https://github.com`, under any owner and repository name; without such an address it SHALL download `releases/latest/download/<asset>`. It SHALL NOT send a request to `api.github.com`.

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

- **WHEN** the wanted version has no such file and the redirect names no tag of the form `v<version>` on `https://github.com`
- **THEN** the wrapper installs from `releases/latest/download` without a comparison

##### Example: latest release without a readable tag

- **GIVEN** no release of the wanted version, and a latest release tagged `2.0.0-hotfix`
- **WHEN** each of the ten wrappers starts
- **THEN** it runs the asset of `releases/latest/download`, and the output contains `the latest release` and `not checked`

##### Example: latest release on another site

- **GIVEN** version 1.0.0 installed, no release of the wanted version, and a redirect of `releases/latest` to the tag `v99.0.0` at each of the four addresses of the Example "redirect to a tag on another site"
- **WHEN** each of the ten wrappers starts
- **THEN** it runs the asset of `releases/latest/download`, the output contains `the latest release` and `not checked`, and it does not name `99.0.0`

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
