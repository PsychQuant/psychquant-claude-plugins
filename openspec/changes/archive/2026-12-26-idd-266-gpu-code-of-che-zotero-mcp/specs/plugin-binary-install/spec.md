## ADDED Requirements

### Requirement: The wrapper of che-zotero-mcp installs the GPU code when it is missing

The server of `che-zotero-mcp` needs `~/bin/mlx.metallib` for semantic search, and ends when it uses the GPU without it. Other programs use a file of that name in the same directory, so the wrapper SHALL only add it: when a file or a link with that name is there, also a link that leads nowhere, the wrapper SHALL leave it as it is and SHALL NOT send a request for it. When there is none, the wrapper SHALL download `releases/download/v<wanted version>/mlx.metallib` into a new file, SHALL compare its SHA-256 with the one that the wrapper names in its own text, and SHALL then give it the name in one step that fails when something has that name already, so that what another program put there meanwhile stays, whenever that was; on a volume without hard links there is no such step, and the file is then not installed. It SHALL say which of the two happened. It SHALL NOT take the file from another release, because the checksum belongs to the wanted one.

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

## MODIFIED Requirements

### Requirement: The wrappers download a release without the GitHub API

The wrappers of `agent-cacher`, `che-apple-notes-mcp`, `che-biblatex-mcp`, `che-duckdb-mcp`, `che-pixel-mcp`, `che-svg-mcp`, `che-things-mcp`, `che-xcode-mcp` and `che-zotero-mcp` start `~/bin/<asset>` and keep the version they last installed in `~/bin/.<asset>.version`; `agent-cacher` installs the asset `cacher-mcp-arm64-macos` as `~/bin/cacher-mcp` with the record `~/bin/.cacher-mcp.version`, and its other program is the subject of a requirement below. Where an Example in this specification has each of the nine wrappers start, the program `cacher` is already in `~/.local/bin` for the wrapper of `agent-cacher`, so that the Example is about its server; the Examples of that requirement are about both programs. For the same reason `~/bin` already has an `mlx.metallib` for the wrapper of `che-zotero-mcp`, and what such an Example says about the files in `~/bin` leaves that file out; the requirement about it is below. The plugins have version numbers of their own, so the wrappers SHALL name the wanted release of the binary in their own text and SHALL NOT use the version of the plugin. A wrapper SHALL install the wanted version when the binary is missing or when the recorded version differs from the wanted one, except in the case of a replaced plugin version below, and SHALL otherwise start the binary without a request, except for the second file of `che-zotero-mcp` below. The wrapper of `agent-cacher` also starts a copy it finds in `/usr/local/bin`, in `~/.local/bin` or in a source build, and SHALL then not install that program.

The wrapper SHALL download `releases/download/v<wanted version>/<asset>` from `github.com`. Only when the server answers that address with 404 SHALL it install the asset of the latest release. It SHALL find that release as the hooks do, through the redirect of `releases/latest` to the address of a tag `v<version>` on `https://github.com`, under any owner and repository name; without such an address it SHALL download `releases/latest/download/<asset>`. It SHALL NOT send a request to `api.github.com`.

After an install the wrapper SHALL record the wanted version, also when it installed the latest release instead, so that it does not download the same file at every start. It SHALL name the release it installed. All messages of a wrapper SHALL go to standard error, because standard output carries the MCP protocol.

`curl` reads the settings in `~/.curlrc` also for a wrapper, because they can hold a proxy. The settings `fail`, `fail-with-body`, `no-clobber`, `verbose` and `remote-time` there SHALL NOT change which release a wrapper installs, whether it compares the checksum, or which files it leaves; and the reason of a failed download SHALL be the error of `curl` with them too.

#### Scenario: A wrapper needs a version that is not installed

- **WHEN** a wrapper starts without the binary, or with another recorded version than the wanted one and without `.orphaned_at` in the directory of its plugin
- **THEN** it installs the wanted version from the release address, records it and starts it

##### Example: all wrappers install and update

- **GIVEN** an empty home directory, or version 1.0.0 installed and recorded as 0.0.1
- **WHEN** each of the nine wrappers starts twice
- **THEN** the first start runs the new version, which has a new inode, mode 0755 and a matching record, no request went to `api.github.com`, and the second start sends no request

#### Scenario: The wanted version has no such file

- **WHEN** the server answers 404 for the wanted version
- **THEN** the wrapper installs the latest release and says so

##### Example: fall back to the latest release

- **GIVEN** a transferred repository whose latest release is tagged `v99.0.0` and which has no release of the wanted version
- **WHEN** each of the nine wrappers starts
- **THEN** it runs the asset it downloaded from `releases/download/v99.0.0`, the output names `v99.0.0` and the wanted version, and the record holds the wanted version

#### Scenario: The latest tag cannot be read

- **WHEN** the wanted version has no such file and the redirect names no tag of the form `v<version>` on `https://github.com`
- **THEN** the wrapper installs from `releases/latest/download` without a comparison

##### Example: latest release without a readable tag

- **GIVEN** no release of the wanted version, and a latest release tagged `2.0.0-hotfix`
- **WHEN** each of the nine wrappers starts
- **THEN** it runs the asset of `releases/latest/download`, and the output contains `the latest release` and `not checked`

##### Example: latest release on another site

- **GIVEN** version 1.0.0 installed, no release of the wanted version, and a redirect of `releases/latest` to the tag `v99.0.0` at each of the four addresses of the Example "redirect to a tag on another site"
- **WHEN** each of the nine wrappers starts
- **THEN** it runs the asset of `releases/latest/download`, the output contains `the latest release` and `not checked`, and it does not name `99.0.0`

#### Scenario: The plugin and its binary have different version numbers

- **WHEN** a wrapper names the release of its binary in its own text
- **THEN** it installs and records that release, whatever the version of the plugin is

##### Example: plugin version 9.9.9

- **GIVEN** a copy of each of the nine plugins whose `plugin.json` has version 9.9.9
- **WHEN** its wrapper starts, with an empty home directory and with version 1.0.0 installed
- **THEN** each installs and records the version in its own text

##### Example: wrapper without plugin.json

- **GIVEN** a copy of each of the nine plugins without a `plugin.json`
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
