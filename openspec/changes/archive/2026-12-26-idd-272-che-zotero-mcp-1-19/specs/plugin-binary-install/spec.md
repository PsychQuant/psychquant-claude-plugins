## MODIFIED Requirements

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
