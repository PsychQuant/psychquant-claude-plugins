# mcp-tcc-responsible-process Specification

## Purpose

How the plugin `mcp-tcc` finds the program whose permissions macOS checks, and how its claims lead to their evidence.

## Requirements

### Requirement: The responsible process is measured

The plugin `mcp-tcc` SHALL have a script that takes process numbers and prints, for each one, the process whose permissions macOS checks: itself, or the number and path of another one. The script SHALL only read, and SHALL work without root. It uses a function of macOS that is not documented; when that function is missing, the script SHALL say so instead of giving an answer.

The skill `tcc-diagnose` SHALL use this script to find the program to authorize, and SHALL use the chain of parent processes only to find the right process number, or when nothing could be measured, and then call the result a guess. Of the commands that start with `swift`, the skills SHALL run only this script without asking for permission.

#### Scenario: The script names the responsible process

- **WHEN** the script gets the number of a running process
- **THEN** it prints one line with the path of the process and who is responsible for it, and exits with 0

##### Example: a process with another one

- **GIVEN** a process for which macOS names another process
- **WHEN** the script gets its number
- **THEN** the line has the number and the path of that other process

##### Example: a process that is its own

- **GIVEN** a process for which macOS names the process itself
- **WHEN** the script gets its number
- **THEN** the line says `responsible for itself`

#### Scenario: The skill measures

- **WHEN** `tcc-diagnose` looks for the program to authorize
- **THEN** it runs the script without a question, and nothing else that starts with `swift`

##### Example: one script without a question

- **GIVEN** both skills
- **WHEN** their lists of allowed tools are read
- **THEN** `tcc-diagnose` allows `swift` only with the path of the script, as the skill runs it, and `tcc-instrument` does not allow it

#### Scenario: The script cannot tell

- **WHEN** there is nothing to measure or no way to measure it
- **THEN** the script says so and does not exit with 0

##### Example: no such process

- **GIVEN** a number that no process has, and the number of a running process after it
- **WHEN** the script gets both
- **THEN** it prints `no answer` for the first, answers for the second, and exits with 1

##### Example: a macOS without the function

- **GIVEN** a system that does not have the function
- **WHEN** the script gets the number of a running process
- **THEN** it prints only a line on stderr that starts with `cannot measure`, and exits with 69

##### Example: wrong arguments

- **GIVEN** no argument, a text that is not a number, zero, or a negative number
- **WHEN** the script runs
- **THEN** it prints only how to use it, on stderr, and exits with 64

---
### Requirement: Claims lead to their evidence

Every reference `E<number>` in the skills, the README and the CLAUDE.md of the plugin SHALL be a row of `references/evidence.md`, and every row SHALL have one of four states: seen by the author, measured by others, inferred, or not verified.

The scope of the plugin SHALL be four permissions: EventKit, Apple Events, Accessibility and Full Disk Access. For the last two the skills SHALL say only which program to authorize and how a server can use its own permission, and SHALL say that nobody has seen the result of authorizing a server for Full Disk Access.

#### Scenario: A claim is looked up

- **WHEN** a reader follows a reference of the plugin
- **THEN** the table has that row, with its state and its source

##### Example: references of the skills

- **GIVEN** both skills, the README and the CLAUDE.md
- **WHEN** their references are collected
- **THEN** each one is in the table

##### Example: one row for each number

- **GIVEN** the table
- **WHEN** its rows are read
- **THEN** the numbers go up by one from E1, and each row has three cells after its number, the second of them one of the four states

##### Example: what nobody has seen

- **GIVEN** both skills and the row E52, which says that Full Disk Access is inferred
- **WHEN** they are read
- **THEN** each skill says that nobody has seen the result, and names E52

---
### Requirement: The advice keeps to its conditions

The skills SHALL give this advice, each with its row of the table:

- An error text of a server names the responsible process that it measured, or says that it could not measure, and does not name a fixed program such as a terminal.
- A dialog appears only in the foreground. The one exception that somebody has seen is EventKit in a background session, for a server that is its own responsible process.
- On macOS 27 an executable without an app bundle cannot be added by hand to the list for Accessibility.
- A permission that is given to a host also serves the other programs that the host is responsible for.
- At start, a server uses its own permission only when that of the host is not enough. For its command `--setup`, it uses its own whatever the host has, unless the user turned that off. It has a Developer ID signature with the hardened runtime before it does either.

The skills SHALL NOT send Accessibility or Full Disk Access to the steps about Info.plist, entitlements, signatures and log lines.

No executable check: these are texts for a reader; whether they say the right thing is decided by reading them against the table.
