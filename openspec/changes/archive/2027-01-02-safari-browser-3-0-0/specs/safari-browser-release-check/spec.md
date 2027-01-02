## MODIFIED Requirements

### Requirement: The hook tells about a newer release

When the installed program names a release number and GitHub's latest release of `PsychQuant/safari-browser` is newer than it, the SessionStart hook of the plugin `safari-browser` SHALL print one line with the latest version, the installed version and what to do. A build made after a release (`v2.9.0-35-g5951ff4`) and a build from an edited tree (`-dirty`) SHALL count as that release. Otherwise the hook SHALL print nothing about releases. The hook SHALL NOT download or replace the program.

The line SHALL say to run `safari-browser self-update` only when that can work: the installed version is 2.8.0 or later, the first release that has the command, and the program has the Developer ID signature of the releases, because the command replaces a program only with one that has the same signer. In every other case the line SHALL give the address of the steps to install a release by hand.

When the first number of the two versions differs, the hook SHALL print a second line, which says that scripts can need changes and gives the address of the changelog of the program.

A release of the repository under another name or owner on github.com SHALL count as well, because GitHub answers the question that way after a rename or a transfer.

The hook SHALL keep comparing the program with its source checkout as `safari-browser-source-check` states, whatever it says about releases.

#### Scenario: There is a newer release

- **WHEN** the latest release is known and the installed program names a release number
- **THEN** the hook prints the line only when the release is newer, with a command that works for that program

##### Example: the command that works

- **GIVEN** the latest release v2.10.0
- **WHEN** the hook runs
- **THEN** its line ends as the table says

| Installed | Signature | End of the line |
|---|---|---|
| `v2.7.0` | that of the releases | the address of the manual steps |
| `v2.7.0-12-g0123abc` | that of the releases | the address of the manual steps |
| `v2.8.0` | that of the releases | `safari-browser self-update` |
| `v2.9.0-3-g0123abc-dirty` | that of the releases | `safari-browser self-update` |
| `v2.9.0` | Developer ID of someone else, Apple Development, or ad hoc | the address of the manual steps |

##### Example: another first number

- **GIVEN** the installed version `v2.9.0`, and the latest release v2.10.0, v3.0.0 or v10.0.0
- **WHEN** the hook runs
- **THEN** it prints the second line for v3.0.0 and v10.0.0, and not for v2.10.0

##### Example: the repository has another name now

- **GIVEN** the installed version `v2.9.0`, and a GitHub that sends the question on to `PsychQuant/new-name`, or to `new-owner/safari-browser`, and from there to the release v2.10.0 of that repository
- **WHEN** the hook runs
- **THEN** it prints the line about v2.10.0

##### Example: the program stays as it is

- **GIVEN** the installed version `v2.9.0` and the latest release v2.10.0
- **WHEN** the hook runs
- **THEN** it calls the program only with `--version`, and the file of the program is unchanged

##### Example: not older than the release

- **GIVEN** the latest release v2.9.0, and the installed version `v2.9.0`, `v2.9.0-dirty`, `v2.9.0-35-g5951ff4`, `v2.10.0` or `v3.0.0-1-g0123abc`
- **WHEN** the hook runs
- **THEN** its output is only the line that says the program is installed

##### Example: behind the checkout as well

- **GIVEN** the installed version `v1.0.0`, a checkout with one later code commit, and the latest release v1.1.0
- **WHEN** the hook runs
- **THEN** it reports the one commit, and prints one line about the release

#### Scenario: The version cannot be compared

- **WHEN** the installed program does not name a release number
- **THEN** the hook does not ask GitHub and says nothing about releases

##### Example: no release number

- **GIVEN** a program that rejects `--version`, or one that answers `unknown`, `0123abc`, `v2.9` or `v2.7.0-beta`
- **WHEN** the hook runs
- **THEN** it makes no network request, and prints no line about a release

---
