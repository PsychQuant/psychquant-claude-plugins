# safari-browser-release-check Specification

## Purpose

What the SessionStart hook of the plugin `safari-browser` says about the latest release of the program, and how often it asks GitHub.

## Requirements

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
### Requirement: The question to GitHub is rare and short

The hook SHALL ask for the latest release only when it did not ask in the last 24 hours, and otherwise use the answer it kept in `~/.cache/safari-browser/latest-release`. The time of that file is the time of the last question, whether or not an answer came; a time in the future SHALL count as no question. The hook SHALL note the time before it asks, and SHALL NOT ask when it cannot note it. Sessions that start at the same moment can each ask once.

The question SHALL be one HTTP request without a body to `https://github.com/PsychQuant/safari-browser/releases/latest`, redirects included, and SHALL end after 3 seconds. When no version comes back, the hook SHALL print nothing about it and keep the earlier answer. It SHALL use only an answer, new or kept, that is three numbers with dots between them, and a new one only from the address of a release on github.com.

#### Scenario: The hook asks once a day

- **WHEN** several sessions start on one day
- **THEN** the first one asks, and the others use its answer

##### Example: second session

- **GIVEN** the program v2.7.0, and v2.8.0 as the answer to the first question
- **WHEN** v2.9.0 is released and the hook runs again, with the last question just now, 23 hours ago, 25 hours ago, and one hour in the future, and the `stat` of GNU coreutils first on PATH
- **THEN** it names v2.8.0 without asking in the first two cases, and asks and names v2.9.0 in the last two

##### Example: no place for the note

- **GIVEN** the program v2.7.0, and a file in the place of the directory `~/.cache`
- **WHEN** the hook runs
- **THEN** it makes no network request, and its output is only the line that says the program is installed

#### Scenario: The question gets no answer

- **WHEN** GitHub cannot be reached, is slow, or answers something else than a release
- **THEN** the session starts without an error text, and the hook does not ask again that day

##### Example: no usable answer

- **GIVEN** the program v2.7.0, no kept answer, and a question that fails, or gets an empty answer, an HTTP 429, the login page of a network, a redirect to another site, also to a release tag there, or a tag that is not a version
- **WHEN** the hook runs twice
- **THEN** it asks once, and both times prints only the line that says the program is installed

##### Example: an earlier answer

- **GIVEN** the program v2.7.0, the kept answer 2.8.0 from long ago, and no network
- **WHEN** the hook runs
- **THEN** it names v2.8.0, and the kept answer stays

##### Example: a server that does not answer

- **GIVEN** the program v2.7.0, and a server that takes the connection and sends nothing
- **WHEN** the hook runs
- **THEN** it finishes, and says nothing about a release
