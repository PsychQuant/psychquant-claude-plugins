## ADDED Requirements

### Requirement: The task is installed for any path

`inbox-install.sh` SHALL install the task of launchd for a project of any path, given as an absolute or a relative path. The plist SHALL hold the absolute path of the project and the name of the log as text only. Each command that the script prints SHALL do the same when it is pasted into a shell, from any directory and in any locale. The script SHALL take a task for its own only when the whole name is the same.

#### Scenario: A person installs the background check

- **WHEN** a person runs `inbox-install.sh <project> install`
- **THEN** launchd gets a plist that it can read, and the printed commands work

##### Example: the plist

- **GIVEN** a home directory without `Library/LaunchAgents`, a project whose name holds `&`, `<`, spaces, quotes, `;`, `$(…)` and a Chinese character, and a log name that holds the tags of another key
- **WHEN** the task is installed, in the locales `C`, ISO 8859-1 and Big5
- **THEN** the plist holds exactly the eight keys of the task and the environment, with the paths and the log name as they are

##### Example: the printed commands

- **GIVEN** the same project
- **WHEN** each printed command runs in a shell from another directory: the check by hand, the state, then the removal
- **THEN** the check writes the offset file of the project, the state says that the task is installed, the removal ends it and deletes the plist, and no part of the name runs

##### Example: relative path

- **GIVEN** a path of the project with `..` in it
- **WHEN** the task is installed
- **THEN** the plist holds the absolute path

### Requirement: The state names an old script

The plist holds the path of the script in the version of the plugin that installed the task. `inbox-install.sh` SHALL say after an installation that it has to run again after an update of the plugin. `status` SHALL say so when the plist names another script than the one of its own version, or cannot be read.

#### Scenario: The plugin is updated

- **WHEN** a person asks for the state after an update
- **THEN** the output says that the task has to be installed again

##### Example: state of the task

- **GIVEN** a task of another project whose name starts the same
- **WHEN** a person asks for the state, installs the task, asks again, and asks once more with the plist of another version and with a plist that cannot be read
- **THEN** the state is first not installed, then installed without a remark, and in the last two cases it says to install again
