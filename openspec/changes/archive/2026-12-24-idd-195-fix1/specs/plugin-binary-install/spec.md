## MODIFIED Requirements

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

### Requirement: The wrapper of agent-cacher installs two programs

The plugin `agent-cacher` has two programs in one release, the command `cacher` and the server `cacher-mcp`. Its wrapper SHALL install, check, record and keep each of them as the requirements above say, on its own, so that a failed download of one changes nothing for the other. It SHALL start the server also when `cacher` could not be installed, because the server does not run it, and SHALL then print the reason. Only when no `cacher-mcp` is there SHALL it end with status 1.

The server SHALL NOT wait for `cacher`: the wrapper looks after `cacher-mcp` first, and then after `cacher` in the background, while the server runs. What it says about `cacher` SHALL still go to standard error, and nothing in the background SHALL hold or write to the standard output of the server. Only one session at a time SHALL look after `cacher` in the background; another one that starts meanwhile SHALL say so and leave it alone. The lock is on `~/bin`, which the wrapper creates when it is missing; where the system cannot lock it, the wrapper SHALL install all the same. Whatever ends the background install, `cacher` SHALL be the complete old or the complete new program, the record SHALL NOT name a version that was not installed, and the next session SHALL be able to install. SIGHUP or SIGTERM SHALL also leave no partial file.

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
