# mcp-tcc-responsible-process Specification

## Purpose

How the plugin `mcp-tcc` finds the program whose permissions macOS checks, and how its claims lead to their evidence.

## Requirements

### Requirement: The responsible process is measured

The plugin `mcp-tcc` SHALL have a script that takes process numbers and prints, for each one, the process whose permissions macOS checks: itself, or the number and path of another one. The script SHALL only read, and SHALL work without root. It uses a function of macOS that is not documented; when that function is missing, the script SHALL say so instead of giving an answer. Each process SHALL get one line: a control character in a path is printed as text.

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

##### Example: a line break in the path

- **GIVEN** a running program whose path has a line break, text that looks like an answer, and a terminal escape
- **WHEN** the script gets its number
- **THEN** it prints one line, with the line break and the escape written as `\n` and `\u{1B}`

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

The scope of the plugin SHALL be four permissions: EventKit, Apple Events, Accessibility and Full Disk Access. For the last two the skills SHALL say which program to authorize and how a server can use its own permission, SHALL say nothing about a key or a log line as if it were known, and SHALL say that nobody has seen the result of authorizing a server for Full Disk Access.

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
- On macOS 27 an executable without an app bundle cannot be added by hand to the list for Accessibility. The user is asked to run its `--setup` instead only when it is the server itself and its `--setup` switches to its own permission first, and is told that nobody has recorded whether this works.
- The command `--setup` gets the permission for the server only when the server switches to its own permission first. Otherwise the terminal that runs it gets the permission. For Accessibility the skills SHALL NOT ask the user to run it then. `tcc-instrument` says this in one place, and every step that has the user run `--setup` for a new permission points to it.
- A permission that is given to a host also serves the other programs that the host is responsible for.

The skills SHALL NOT ask a project that needs only Accessibility or Full Disk Access for an Info.plist, for entitlements or for log lines: nobody has data about them for these two. Such a project signs its program in the same steps as the others. Each check of an Info.plist or of entitlements SHALL say itself that it is for a project that has them, and what is left for this project is the hardened runtime and the team of the signature.

#### Scenario: Somebody follows the advice

- **WHEN** a reader gets to a piece of advice in a skill
- **THEN** its conditions and its row are in the same place

##### Example: each piece has its row

- **GIVEN** both skills
- **WHEN** the line for the error text, the dialog, the bare executable and the host is read
- **THEN** the lines name E45, E54, E55 and E48

##### Example: a request through setup

- **GIVEN** the line of `tcc-diagnose` about an executable without an app bundle
- **WHEN** it is read
- **THEN** it has both conditions for `--setup`, says that the result is not recorded, and says who gets the permission otherwise

##### Example: who gets the permission of setup

- **GIVEN** the skill `tcc-instrument`
- **WHEN** a step has the user run `--setup`
- **THEN** it points to the place that says who gets the permission, and that place says not to run it for Accessibility when the server does not switch first

##### Example: a project without the steps for a key

- **GIVEN** both skills
- **WHEN** a project needs only Accessibility or Full Disk Access
- **THEN** the minimum, each check of an Info.plist or of entitlements, each `--entitlements`, and each row of `tcc-diagnose` that leads to those steps says which projects it is for

---
### Requirement: A server switches to its own permission

The skill `tcc-instrument` SHALL describe how a server becomes its own responsible process, with these conditions:

- At start, the server switches only when the permission of the host is not enough. For its command `--setup`, it switches whatever the host has, unless the user turned that off.
- A shipped program has a Developer ID signature with the hardened runtime before it uses its own permission.
- It looks up the undocumented functions at run time, and goes on as before when one is missing or the switch fails.
- It marks that it has switched, so it does not switch again and again.
- It does not switch when it is already its own responsible process, or for a command that needs no permission, such as `--version`.
- The user can turn the switch off.
- A server that switches at start says why on stderr.

The skill SHALL say what this costs: every program that runs as the same user can start the server and so use its permission.

#### Scenario: A server switches to its own permission

- **WHEN** a reader adds the switch to a server
- **THEN** the skill gives every condition and the cost in one part

##### Example: what the skill asks for

- **GIVEN** the part of `tcc-instrument` about self-disclaim
- **WHEN** it is read
- **THEN** it has each condition above and the cost, with E51 for when to switch
