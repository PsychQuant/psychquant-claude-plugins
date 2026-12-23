# mcp-tcc-responsible-process Specification

## Purpose

How the plugin `mcp-tcc` finds the program whose permissions macOS checks, and how its claims lead to their evidence.

## Requirements

### Requirement: The responsible process is measured

The plugin `mcp-tcc` SHALL have a script that takes process numbers and prints, for each one, the process whose permissions macOS checks: itself, or the number and path of another one. The script SHALL only read, and SHALL work without root. It uses a function of macOS that is not documented; when that function is missing, the script SHALL say so instead of giving an answer.

The skill `tcc-diagnose` SHALL use this script to find the program to authorize, and SHALL use the chain of parent processes only to find the right process number, or when nothing could be measured, and then call the result a guess.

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
