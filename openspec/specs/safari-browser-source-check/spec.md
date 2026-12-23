# safari-browser-source-check Specification

## Purpose

What the SessionStart hook of the plugin `safari-browser` says about the installed program and the source checkout it was built from.

## Requirements

### Requirement: The user can name the place of the source checkout

The SessionStart hook of the plugin `safari-browser` SHALL compare the installed program with the source checkout in the directory that the environment variable `SAFARI_BROWSER_SOURCE_DIR` names, and in `~/Developer/safari-browser` when the variable is not set or empty. The value `~`, and a `~/` at its start, SHALL mean the home directory, because a settings file does not expand them. Every other value that starts with neither `/` nor `.` SHALL be a relative path, and the hook SHALL write it with `./` in front: it is not an option, and a shell does not expand it. A directory is a checkout when it holds `.git`, as a directory or as a file.

When the program is installed, the variable is set and its directory holds no checkout, the hook SHALL say so, name the variable and the directory, and say that it did not compare. When the variable is not set, a missing checkout SHALL stay unmentioned for an installed program, because most users have none.

When the program is not installed and git can clone into the place, the hook SHALL print the command that clones the source into that directory, for the default place as for a named one. A shell SHALL read the directory in that command as one argument.

git can clone into a place that is an empty directory, or that does not exist while the nearest thing that exists above it is a directory; the user must be able to list the empty directory, and to enter and write in either one. The hook SHALL suggest no place whose path goes from a directory that does not exist to `.` or `..`. git refuses such a path when it ends there, because it makes the directory first and then finds it in its way; into the others it can clone, but `new/../browser` leaves an empty `new` behind.

When the program is not installed, the place holds no checkout, and it is such a path, or git cannot clone into it, or the hook cannot find out, the hook SHALL say that it found no checkout, name the place, and ask for another or an empty directory that `SAFARI_BROWSER_SOURCE_DIR` names. The reason that it gives SHALL be the true one: for a path that goes from a directory that does not exist to `.` or `..`, exactly that, whatever is in the place that it leads to; for every other place, that something else is there, or that it cannot be read or written. When the nearest thing that exists above such a path is not a directory that the user can enter and write in, the second reason counts. It SHALL NOT print a command that clones into that place or builds there.

#### Scenario: The checkout is not in the default place

- **WHEN** the variable names the directory of the checkout
- **THEN** the hook compares the program with that checkout

##### Example: checkout in another place

- **GIVEN** a checkout with two later code commits in a directory with a space in its name, none in the default place, and the variable set to its path or to the same path written with `~/`
- **WHEN** the hook runs
- **THEN** it reports two commits touching the compiled code and names that directory

##### Example: the variable wins over the default place

- **GIVEN** a checkout with one later code commit in the default place, and one with two that the variable names
- **WHEN** the hook runs with the variable, and with an empty one
- **THEN** it reports two commits with the variable and one with the empty variable

##### Example: linked worktree

- **GIVEN** the variable set to a linked worktree of a checkout with two later code commits
- **WHEN** the hook runs
- **THEN** it reports the two commits

#### Scenario: There is no checkout

- **WHEN** the directory holds no checkout
- **THEN** the hook mentions it for an installed program only when the user named a place, and otherwise says how to clone the source

##### Example: named place without a checkout

- **GIVEN** the program installed, and the variable set to a directory that does not exist, or to one without `.git`
- **WHEN** the hook runs
- **THEN** the output names the variable and the directory, and says that the program was not compared

##### Example: default place without a checkout

- **GIVEN** the program installed, no checkout in the default place, and the variable not set or empty
- **WHEN** the hook runs
- **THEN** the output is only the line that says the program is installed

##### Example: clone command

- **GIVEN** no installed program, a UTF-8 locale, and as the default place or as the named one a directory that does not exist, or an empty one, with a space, a dollar sign and `王` in its path
- **WHEN** the hook runs and a shell reads the `git clone` command that it prints
- **THEN** the last argument of the command is that directory

##### Example: place with other files

- **GIVEN** no installed program, and as the default place or as the named one a directory that holds only a `Makefile`, only a hidden file, or a file in the place of the directory
- **WHEN** the hook runs
- **THEN** the output names the place and `SAFARI_BROWSER_SOURCE_DIR`, says that it found no checkout, and has no command with that place in it

##### Example: place that git cannot use

- **GIVEN** no installed program, and the variable set to a directory that cannot be listed or written, to a path below a directory that cannot be searched, to a file with a slash after its name, to a path below a file, to a symbolic link that leads nowhere or a path below it, or to `..` after a file, after such a link, or after a missing directory where none can be made
- **WHEN** the hook runs
- **THEN** the output names the place once, says that it found no checkout there and that something else is in that place or it cannot be read or written, and has no command with that place in it

##### Example: place that starts with a dash

- **GIVEN** no installed program, and the variable set to `-R`, which does not exist
- **WHEN** the hook runs
- **THEN** the `git clone` command that it prints ends with `./-R`

##### Example: relative place that a shell would expand

- **GIVEN** no installed program, and the variable set to `~root`, `~nobody-has-this-name`, `~+`, `=ls`, `a=~` or `plain`, none of which exists in the current directory
- **WHEN** the hook runs, and bash and zsh read the `git clone` command that it prints
- **THEN** the last argument of the command is the value with `./` in front

##### Example: the home directory as the place

- **GIVEN** the variable set to `~`
- **WHEN** the hook runs without an installed program, and with one while the home directory is a checkout with one later code commit
- **THEN** it names the home directory as the place without a checkout and prints no command with it, and then it reports the one commit

##### Example: way back out of a missing directory

- **GIVEN** no installed program, a directory `new` that does not exist, and the variable set to the path of `new/..`, `new/.`, `new/../`, `new//..`, `new/deeper/..`, `new/./browser`, `new/../browser` or `new/../full`, where `full` is a directory that is not empty
- **WHEN** the hook runs
- **THEN** the output names the place once, says that it found no checkout there and that the path has `.` or `..` after a directory that does not exist, and has no command with that place in it; for `../browser` after a directory that exists, it prints the `git clone` command

---
### Requirement: File times are read with the tools of the system

When the installed program cannot say which commit it was built from, the hook compares the time of its file with the time of the last code commit. It SHALL read and write these times with `/usr/bin/stat` and `/bin/date`, not with the commands of those names that PATH finds first: in GNU coreutils the options `-f` of `stat` and `-r` of `date` mean something else.

#### Scenario: The program cannot say which commit it was built from

- **WHEN** the installed program names no commit and its file is older than the last code commit
- **THEN** the hook says that the program is older than its source, with both times

##### Example: GNU tools first on PATH

- **GIVEN** the time zone of Taipei, a program that reports `unknown` whose file is from 2026-01-02 08:00, a last code commit from 2026-01-05 08:00, and a `stat` without `-f` and a `date` without `-r` for seconds first on PATH
- **WHEN** the hook runs
- **THEN** the output contains `older than its source (binary 2026-01-02 08:00, source 2026-01-05 08:00)`, and nothing goes to standard error

<!-- @trace
source: idd-208-system-file-tools
updated: 2026-12-24
code:
  - plugins/che-bot-toolkit/hooks/inbox-check.sh
  - plugins/safari-browser/hooks/check-cli.sh
  - tests/che-bot-toolkit/test_inbox_check.py
  - tests/safari-browser/test_check_cli.py
-->
