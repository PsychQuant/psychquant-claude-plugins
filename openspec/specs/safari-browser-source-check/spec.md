# safari-browser-source-check Specification

## Purpose

What the SessionStart hook of the plugin `safari-browser` says about the installed program and the source checkout it was built from.

## Requirements

### Requirement: The user can name the place of the source checkout

The SessionStart hook of the plugin `safari-browser` SHALL compare the installed program with the source checkout in the directory that the environment variable `SAFARI_BROWSER_SOURCE_DIR` names, and in `~/Developer/safari-browser` when the variable is not set or empty. A `~/` at the start of the variable SHALL mean the home directory, because a settings file does not expand it. A directory is a checkout when it holds `.git`, as a directory or as a file.

When the variable is set and its directory holds no checkout, the hook SHALL say so, name the variable and the directory, and say that it did not compare. When the variable is not set, a missing checkout SHALL stay unmentioned, because most users have none.

#### Scenario: The checkout is not in the default place

- **WHEN** the variable names the directory of the checkout
- **THEN** the hook compares the program with that checkout

##### Example: checkout in another place

- **GIVEN** a checkout with two later code commits in a directory with a space in its name, none in the default place, and the variable set to its path or to the same path written with `~/`
- **WHEN** the hook runs
- **THEN** it reports two commits touching the compiled code and names that directory

##### Example: the variable wins over the default place

- **GIVEN** an up-to-date checkout in the default place, and one with two later code commits that the variable names
- **WHEN** the hook runs with the variable, and with an empty one
- **THEN** it reports the two commits only with the variable

##### Example: linked worktree

- **GIVEN** the variable set to a linked worktree of a checkout with two later code commits
- **WHEN** the hook runs
- **THEN** it reports the two commits

##### Example: clone command for a named place

- **GIVEN** no installed program, and the variable set to a directory that does not exist and has a space and a dollar sign in its name
- **WHEN** the hook runs and a shell reads the `git clone` command that it prints
- **THEN** the last argument of the command is that directory

#### Scenario: There is no checkout

- **WHEN** the installed program is there and no checkout is
- **THEN** the hook mentions it only when the user named a place

##### Example: named place without a checkout

- **GIVEN** the variable set to a directory that does not exist, or to one without `.git`
- **WHEN** the hook runs
- **THEN** the output names the variable and the directory, and says that the program was not compared

##### Example: default place without a checkout

- **GIVEN** no checkout in the default place, and the variable not set or empty
- **WHEN** the hook runs
- **THEN** the output is only the line that says the program is installed
