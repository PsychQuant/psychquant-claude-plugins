## MODIFIED Requirements

### Requirement: The wrappers download a release without the GitHub API

The wrappers of `che-apple-notes-mcp`, `che-duckdb-mcp`, `che-latex-mcp`, `che-pixel-mcp`, `che-svg-mcp`, `che-things-mcp`, `che-xcode-mcp` and `che-zotero-mcp` start `~/bin/<asset>` and keep the version they last installed in `~/bin/.<asset>.version`. A wrapper wants the version in the `plugin.json` of its plugin; the wrapper of `che-latex-mcp` has its version in its own text. A wrapper SHALL install the wanted version when the binary is missing or when the recorded version differs from the wanted one, and SHALL otherwise start the binary without a request. The wrapper of `che-latex-mcp` also starts a copy it finds in `/usr/local/bin`, in `~/.local/bin` or in a source build, and SHALL then install nothing.

The wrapper SHALL download `releases/download/v<wanted version>/<asset>` from `github.com`. Only when the server answers that address with 404, or when the wrapper cannot read which version it wants, SHALL it install the asset of the latest release; an answer of 404 SHALL count as such also when `~/.curlrc` tells `curl` to fail on error statuses. It SHALL find that release as the hooks do, through the redirect of `releases/latest` to a tag `v<version>`; without such a tag it SHALL download `releases/latest/download/<asset>`. It SHALL NOT send a request to `api.github.com`.

After an install the wrapper SHALL record the wanted version, also when it installed the latest release instead, so that it does not download the same file at every start; it records `unknown` when it cannot read the wanted version. It SHALL name the release it installed. All messages of a wrapper SHALL go to standard error, because standard output carries the MCP protocol.

#### Scenario: A wrapper needs a version that is not installed

- **WHEN** a wrapper starts without the binary, or with another recorded version than the wanted one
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

##### Example: curl is configured to fail

- **GIVEN** the same release, and `fail` in `~/.curlrc`
- **WHEN** each of the eight wrappers starts
- **THEN** it runs the asset of `v99.0.0`

#### Scenario: The latest tag cannot be read

- **WHEN** the wanted version has no such file and the redirect names no tag of the form `v<version>`
- **THEN** the wrapper installs from `releases/latest/download` without a comparison

##### Example: latest release without a readable tag

- **GIVEN** no release of the wanted version, and a latest release tagged `2.0.0-hotfix`
- **WHEN** each of the eight wrappers starts
- **THEN** it runs the asset of `releases/latest/download`, and the output contains `the latest release` and `not checked`

#### Scenario: The wrapper cannot read which version it needs

- **WHEN** the plugin has no readable `plugin.json`
- **THEN** the wrapper installs the latest release when the binary is missing, and starts the installed binary otherwise

##### Example: unreadable plugin version

- **GIVEN** a copy of the wrapper without a `plugin.json`, for each wrapper except that of `che-latex-mcp`
- **WHEN** it starts with an empty home directory, and with version 1.0.0 installed
- **THEN** the first start installs the latest release and records `unknown`, and the second one runs version 1.0.0 and sends no request

#### Scenario: The latex binary is installed elsewhere

- **WHEN** the wrapper of `che-latex-mcp` finds no `~/bin/che-latex-mcp` but a copy in another of its places
- **THEN** it starts that copy

##### Example: latex copy in a second directory

- **GIVEN** version 1.0.0 of `che-latex-mcp` in `~/.local/bin` only
- **WHEN** the wrapper starts
- **THEN** it runs version 1.0.0, sends no request and creates no `~/bin/che-latex-mcp`

---
### Requirement: A wrapper checks its download and replaces the binary by rename

A wrapper SHALL download into a new file next to the binary, SHALL give it mode 0755 and SHALL rename it over the binary. When the version of the downloaded release is known, the wrapper SHALL compare the SHA-256 of the file with the value that the release publishes, read as the hooks read it: from the `<asset>.sha256` file, and otherwise from the digest on the release page. When it cannot compute the SHA-256 of the file, it SHALL refuse the download. When it can read no published value, or does not know the version, it SHALL install the file and SHALL state that it was not checked. A wrapper that is killed during a download can leave its new file behind; the next install SHALL remove such files once they are older than one hour, also when `~/bin` is a symbolic link, and SHALL leave younger ones, which can belong to another session.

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

- **GIVEN** empty home directories whose names contain Chinese characters and a space, a backslash, a quote, a dollar sign with a backtick and a semicolon, or a leading dash with an asterisk
- **WHEN** each of the eight wrappers starts
- **THEN** it runs the new version as a checked download, and `~/bin` holds only the binary and its record

---
### Requirement: A wrapper whose download fails keeps the installed binary and names the reason

When a download fails, the wrapper SHALL leave an installed binary and its record unchanged, SHALL print a warning with the reason and SHALL start that binary; the next start tries again. An installed binary is one that is there when the download has failed, so a copy that another session installed during the download counts. Without an installed binary it SHALL print the reason and where to install by hand, and SHALL end with status 1. In both cases it SHALL remove its new file. The reason SHALL tell these cases apart: GitHub refused the request with status 403 or 429, as it does after too many requests; the release has no such file, status 404; another status; the first line of the error of `curl` when no complete answer came; a checksum that does not match; and a checksum that cannot be computed.

A wrapper SHALL give up a download that has no connection after 10 seconds or is not complete after 300 seconds, and each request for a version or a checksum after 10 seconds, so that an installed binary still starts when the network does not answer.

#### Scenario: A wrapper cannot download

- **WHEN** the server refuses the request, does not have the file, or cannot be reached, or the connection ends early
- **THEN** the wrapper names that reason, and starts the installed binary when there is one

##### Example: each reason is shown

- **GIVEN** a server that answers 403, 429, 404 or 500, a name that cannot be resolved, a certificate that `curl` refuses with several lines of text, or a transfer that stops after a third of the file
- **WHEN** each of the eight wrappers starts, with an empty home directory and with version 1.0.0 installed
- **THEN** the line with the warning or the error names the status or contains the error of `curl`, version 1.0.0 still runs with the same inode and record or the exit status is 1, no other file is left, and the latest release was tried only after status 404

#### Scenario: The server of a wrapper download is slow

- **WHEN** a wrapper sends its requests
- **THEN** each of them has a time limit

##### Example: requests of the wrappers are limited

- **GIVEN** no release of the wanted version and no `.sha256` file
- **WHEN** each of the eight wrappers starts
- **THEN** both downloads were made with limits of 10 seconds for the connection and 300 seconds in all, and the requests for the redirect, the `.sha256` file and the release page with a limit of 10 seconds each

#### Scenario: Another session installs the binary during the download

- **WHEN** a first download fails and the binary is there by then
- **THEN** the wrapper starts it

##### Example: start the copy of the other session

- **GIVEN** an empty `~/bin`, and a download that ends early after another session has installed the binary
- **WHEN** each of the eight wrappers starts
- **THEN** it prints the warning and runs the binary of the other session
