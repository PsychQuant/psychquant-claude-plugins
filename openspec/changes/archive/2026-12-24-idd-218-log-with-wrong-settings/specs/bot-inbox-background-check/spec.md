## MODIFIED Requirements

### Requirement: The log stays short

`inbox-daemon.sh` SHALL keep the last 200 lines of its log when it starts, also for a check that fails, for settings without a group or a repository, and for `--dry-run`. It SHALL write them into the same file, because launchd holds that file open for what the script prints.

#### Scenario: The log grows

- **WHEN** a check starts
- **THEN** the older lines are gone, and what comes later is still in the log

##### Example: long log

- **GIVEN** a log of 300 lines that another program holds open, and a check that fails
- **WHEN** the check ran and the other program writes a line
- **THEN** the log starts with line 101, and holds the answer that was refused and then the line of the other program; with settings that name no group, a log of 300 lines has 200 after the check
