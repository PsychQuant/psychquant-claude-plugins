## ADDED Requirements

### Requirement: One check of a project at a time

While `inbox-daemon.sh` checks a project, a second start for the same project SHALL ask nobody, change no file but the log, say so there and end with status 0. The project SHALL count as the same by its full path as the system names it, however a person writes it, and not by the name of its folder. A check that ended in any way SHALL not stop a later one, also when a program that its session started still runs.

The file that marks a running check SHALL be in `~/Library/Application Support/bot-inbox/`, a folder that only the user can read and write, and SHALL hold nothing. When the script cannot make it, it SHALL ask nobody and end with an error. A file that an older version left in `/tmp` SHALL have no effect, and the script SHALL not delete it: other accounts can write there.

#### Scenario: Two checks start

- **WHEN** a check starts while another one runs
- **THEN** it waits for its next turn only when both are for the same project

##### Example: one check of a project at a time

- **GIVEN** a check whose session has not answered yet
- **WHEN** a second check starts with the path of the same project, with a symbolic link to it or with the path in other letter case, and one for another project with the same name
- **THEN** the second check asks nobody, writes no offset file and says in the log that another one runs, and the other project is checked. After the first check ended, or was killed while its session still runs, the next check works as usual

##### Example: place of the lock

- **GIVEN** a home folder without `Library`
- **WHEN** the background check runs
- **THEN** `Library/Application Support/bot-inbox` holds one empty file whose name does not show the project, only the user can open the folder, and the script does not name `/tmp`; when the home folder cannot hold the file, the script asks nobody and ends with status 1
