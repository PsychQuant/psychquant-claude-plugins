## MODIFIED Requirements

### Requirement: The task is installed for any path

`inbox-install.sh` SHALL install the task of launchd for a project of any path, given as an absolute or a relative path. The plist SHALL hold the absolute path of the project, as the folder to work in and nowhere else, and that of the log, both as text only. It SHALL be in the binary format, whatever the names are: when Python writes XML, it turns a carriage return in a name into a line break, and refuses most other control characters. The names of the log, the offset file and the pending file in the settings SHALL count from the folder of the project when they are relative, and as they are when they are absolute. Each command that the script prints SHALL do the same when it is pasted into a shell, from any directory and in any locale.

The PATH in the plist SHALL start with the folder of the `claude` that the script finds, because launchd does not read the settings of a shell. When it finds none, the script SHALL say so and install nothing. It SHALL do the same when it cannot open the log to write, or when the log is a pipe, which waits for a reader: nobody would read why a check failed. `status` SHALL say when the log is a folder.

#### Scenario: A person installs the background check

- **WHEN** a person runs `inbox-install.sh <project> install`
- **THEN** launchd gets a plist that it can read, and the printed commands work

##### Example: the plist

- **GIVEN** a home directory without `Library/LaunchAgents`, a project whose name holds `&`, `<`, spaces, quotes, `;`, `$(…)` and a Chinese character, and a log name that holds the tags of another key, or a log with an absolute path outside the project
- **WHEN** the task is installed, in the locales `C`, ISO 8859-1 and Big5
- **THEN** the plist is in the binary format and holds exactly the eight keys of the task and the environment, with the paths and the log name as they are

##### Example: names that XML cannot hold

- **GIVEN** a project folder, a log and a folder of `claude` whose names each hold a carriage return, a carriage return before a line break, or other control characters; and a project with a usual name, where only the other two hold a carriage return
- **WHEN** the task is installed, its state is asked for, and it is removed
- **THEN** the plist that launchd gets has the three names as they are, the state says that the task is installed, and nothing is left

##### Example: place of claude

- **GIVEN** a `claude` in a folder with a space in its name, which PATH names with a relative path, and a PATH without any
- **WHEN** a person installs the task
- **THEN** the PATH in the plist finds that `claude` from every directory; without any, there is no plist and no task, and the output says why

##### Example: no place for the log

- **GIVEN** settings with a log that is a folder, given as a relative or an absolute path, that is a pipe, that is empty, or that is in a folder that does not exist
- **WHEN** a person installs the task
- **THEN** there is no plist and no task, and the output names `log_file`. With a good log, only the owner can read the new file, and when a folder takes its place later, `status` says so

##### Example: the printed commands

- **GIVEN** the same project
- **WHEN** each printed command runs in a shell from another directory: the check by hand, the state, then the removal
- **THEN** the check writes the offset file of the project, the state says that the task is installed, the removal ends it and deletes the plist, and no part of the name runs

##### Example: relative path

- **GIVEN** a path of the project with `..` in it
- **WHEN** the task is installed
- **THEN** the plist holds the absolute path
