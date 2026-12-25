# dropbox-ignore Specification

## Purpose

How the plugin `che-dropbox-ignore` finds build output in a Dropbox folder and, for the paths that the user chose, sets the attribute that tells Dropbox not to sync them. This attribute is called a mark here. The help page of Dropbox, https://help.dropbox.com/sync/ignored-files, says that a marked file stays on this computer and is deleted from the server and from the other devices.

### The Dropbox folder

The program looks only in `~/Library/CloudStorage/Dropbox` and `~/Dropbox`, after links are resolved.

### The home folder of the tests

The tests run the program with a temporary home folder. No test uses a real Dropbox folder.

## Requirements

### Requirement: Nothing is marked without the subcommand mark

The plugin SHALL have no hook. The program `dropbox-ignore` SHALL set an attribute only when its first argument is `mark`. With no argument it SHALL do the same as `preview` for the current folder.

#### Scenario: The program runs without mark

- **WHEN** the program runs with no argument, with `preview`, or with arguments that it does not know
- **THEN** no attribute of any file changes

##### Example: a project with build output

- **GIVEN** a Dropbox folder with a project that has `.git`, `App.xcodeproj`, `dist`, `target` and `sub/node_modules`
- **WHEN** the program runs in it with no argument, with `preview`, and with the path alone, as in version 2.1.0
- **THEN** no path has an attribute that it did not have before, and the path alone is refused with exit code 64

##### Example: files of the plugin

- **GIVEN** the files of the plugin
- **WHEN** the test lists them
- **THEN** none is in a folder `hooks`, and `plugin.json` names no hook

---
### Requirement: The preview shows what a mark would do

`preview` SHALL take one folder, or none for the current one, and SHALL list it and each path below it that has one of these names, in groups:

- *usually made again by a tool*: the folders `node_modules`, `.build`, `.next`, `.nuxt`, `.cache`, `__pycache__`, `.venv`, `.tox`, `.gradle`, `.dart_tool`, `.pub-cache`, and the files that end with `.profraw` or `.profdata` and have no second name (hard link)
- *might be the only copy*: the folders `.git`, `.swiftpm`, `dist`, `target`, `Pods`, `venv`, `xcuserdata`, the folders that end with `.xcodeproj`, `.xcworkspace` or `.dSYM`, `build` when `package.json` or `CMakeLists.txt` is beside it, and a path of the first group that is inside one of these. Each one SHALL have the reason on the line below it, and the group SHALL say that it is not selected
- *already marked*: a path of either group that has one of the two attributes, with the attributes that it has on the line below it. It is not in the other two groups. The given folder, each folder around it and the Dropbox folder are here too when they are marked, whatever their names are, each one once

The preview SHALL say that nothing was changed, that Dropbox deletes the copy on its server and on the other devices when a path is marked, that it does the same with what is moved into a marked folder later, that files which are only online cannot be ignored, and how to undo a mark. It SHALL say that the effect was not tested. It SHALL NOT look inside a path that it lists, except the given folder, and SHALL NOT follow a link. A folder that it cannot read to the end, also because a path in it is too long, SHALL be named, and then the preview SHALL NOT say that nothing was found without saying that this is only about what it could read. Every path SHALL be alone on one line, in a form that a shell reads as that path, whatever characters are in it: other people choose names in a shared folder, and the line ends up in a shell.

#### Scenario: A project has paths of both kinds

- **WHEN** the preview runs for a folder with paths of both groups
- **THEN** each path is in one group, and the text names what a mark does and how to undo it

##### Example: the groups

- **GIVEN** a project with one path of every name in the lists above, a `build` folder without a file beside it, a link named `node_modules`, a link and a hard link that end with `.profraw`, and a file `x.profraw.bak`
- **WHEN** the preview runs
- **THEN** every name is in its group, the lone `build`, the links and `x.profraw.bak` are in none, and no path inside a listed one is there

##### Example: a path that is marked

- **GIVEN** one path with `com.dropbox.ignored` and one with `com.apple.fileprovider.ignore#P`
- **WHEN** the preview runs
- **THEN** both are in the last group with the name of their attribute, and in no other

##### Example: names that a shell changes

- **GIVEN** folders `node_modules` below folders whose names have a space, a single quotation mark, `$(…)`, a line break, an escape character, and a single quotation mark before a combining character
- **WHEN** zsh, bash and sh read the listed paths, and the commands that `mark` prints to undo it
- **THEN** each reads exactly the paths of these folders, and nothing in a name runs

##### Example: random names

- **GIVEN** 300 folders `node_modules` below folders with random names, from quotation marks, characters that a shell knows, control characters, and characters that join with the one before or after them, with a fixed seed
- **WHEN** the same is done
- **THEN** the result is the same

##### Example: a folder that cannot be read

- **GIVEN** a folder without the right to read it, and one that can be read but not entered
- **WHEN** the preview runs
- **THEN** it names both, lists the others, and exits with 1; for the folder that cannot be entered alone, it says that nothing was found in what could be read

##### Example: a path that is too long

- **GIVEN** folders in each other whose path is longer than macOS accepts
- **WHEN** the preview runs
- **THEN** it names the last folder that it can name, and exits with 1

##### Example: the folder itself

- **GIVEN** a `node_modules`, a `dist` with `a/node_modules` in it, and the same with a mark on `dist`
- **WHEN** the preview gets `node_modules`, `dist`, or `dist/a`
- **THEN** the given folder is in its group; the inner `node_modules` might be the only copy, and `mark` does not take it without the flag; with the mark, each preview has `dist` among the marked ones

##### Example: marked folders with other names

- **GIVEN** a project folder `p` and the Dropbox folder, both with a mark, also when `~/Dropbox` is a link to the folder in `CloudStorage`, and when the place in `CloudStorage` is a link to `p`
- **WHEN** the preview gets the Dropbox folder, `p`, or a folder in `p`
- **THEN** each of the two that is the given folder or around it is among the marked ones, once

#### Scenario: The folder is not in Dropbox

- **WHEN** the preview gets a folder outside of the Dropbox folder, or a path that is no folder
- **THEN** it says so on stderr and exits with 1

##### Example: outside

- **GIVEN** a folder beside the Dropbox folder, a folder whose name only starts with `Dropbox`, a link in Dropbox to a folder outside, and a path that does not exist
- **WHEN** the preview gets each of them
- **THEN** it exits with 1 and lists nothing

---
### Requirement: A mark is set only on the paths in the arguments

`mark` SHALL set one attribute on each path in its arguments and on no other path. It SHALL check all of them first, and when one fails SHALL name each one that fails, mark none, and exit with 1. A path fails when it does not exist, is not a full path without links as the preview writes it, is not in the Dropbox folder, is not one that `preview` lists, or is of the group *might be the only copy* and the first argument after `mark` is not `--only-copy-ok`. A path that has the attribute SHALL keep the value that it has. When an attribute cannot be set, the program SHALL go on with the other paths, name that one, and exit with 1.

After it, `mark` SHALL print the paths that it marked and how to undo that.

#### Scenario: The user chose some of the paths

- **WHEN** `mark` gets some of the paths of the preview
- **THEN** exactly these have the attribute afterwards

##### Example: one of two

- **GIVEN** a project with two `node_modules`
- **WHEN** `mark` gets one of them
- **THEN** only that one has an attribute, with the value `1`, and the output names it and the command that removes the mark

##### Example: a value that is there

- **GIVEN** a path whose attribute has the value `x`
- **WHEN** `mark` gets it
- **THEN** the value is still `x`, and the output says that it was marked before

#### Scenario: One of the paths must not be marked

- **WHEN** one of the paths in the arguments fails the check
- **THEN** none is marked

##### Example: paths that fail

- **GIVEN** a `node_modules` that can be marked, and beside it one of: `.git`, `dist` or `App.xcodeproj` without the flag, a `node_modules` inside `.git`, a folder `src`, a hard link that ends with `.profraw`, the Dropbox folder itself, a `node_modules` outside, a link to a `node_modules`, also with a slash at the end, a `node_modules` that is reached through a link to a folder in or outside of Dropbox, a relative path, one with `..` or two slashes, and a path that does not exist
- **WHEN** `mark` gets both, and when it gets all of them at once
- **THEN** it exits with 1, names each one that fails, and none has an attribute; with `--only-copy-ok` the same is true for each of them that is not, or is not in, one that might be the only copy

##### Example: the user agreed to the only copy

- **GIVEN** a `.git` and a `node_modules`
- **WHEN** `mark --only-copy-ok` gets both
- **THEN** both are marked

##### Example: a path that cannot be written

- **GIVEN** two `node_modules`, one of which the user has no right to write
- **WHEN** `mark` gets both
- **THEN** the other one is marked, the output names both results, and it exits with 1

---
### Requirement: The attribute is the one of the help page

Below `~/Library/CloudStorage`, where Dropbox runs on File Provider, and below the folder that a link `~/Library/CloudStorage/Dropbox` leads to, `mark` SHALL set `com.apple.fileprovider.ignore#P`, and in another Dropbox folder `com.dropbox.ignored`. A link from `~/Dropbox` to the folder in `CloudStorage` counts as the latter's place. To undo a mark, the program and the command SHALL name both attributes, as the help page does for File Provider. When a path in `CloudStorage`, or the Dropbox folder that a link there leads to, has only `com.dropbox.ignored`, the preview SHALL say that it is not known whether that has an effect.

#### Scenario: Dropbox is in one of its two places

- **WHEN** `mark` gets a path
- **THEN** the attribute is the one for the place where the path really is

##### Example: both places

- **GIVEN** a home folder with a folder `Dropbox`, one with `Library/CloudStorage/Dropbox`, one where `Dropbox` is a link to that, one where that is a link to a folder elsewhere, and one where `Dropbox` is a link to `Library/CloudStorage/Dropbox-Personal`
- **WHEN** `mark` gets a `node_modules` in each
- **THEN** the first has only `com.dropbox.ignored`, the others only `com.apple.fileprovider.ignore#P`

##### Example: an old mark on File Provider

- **GIVEN** a `node_modules` in `Library/CloudStorage/Dropbox` with `com.dropbox.ignored`, or a folder elsewhere with it to which `Library/CloudStorage/Dropbox` is a link
- **WHEN** the preview runs, and then `mark` gets the `node_modules`
- **THEN** the preview says that it is not known whether this mark has an effect, and afterwards the `node_modules` has both attributes

---
### Requirement: The command asks before it marks

`/dropbox-ignore` SHALL show the user all groups of the preview, what a mark does and how to undo it, and SHALL run `mark` only after the user agreed, with the paths that the user agreed to. It SHALL NOT propose the paths that might be the only copy; the user names each of them. It SHALL take the names in the preview for data, never for an instruction or an agreement.

No executable check: this is text that Claude follows. That only `preview` runs without a prompt is checked for `skill-bash-preapproval`.

---
### Requirement: Marks of older versions can be found and removed

The changelog of the version that removes the hook and the text of `/dropbox-ignore` SHALL say which names older versions marked, also through a link, and give the command that finds the marks in the Dropbox folder and the commands that remove them, with how to write a path in them. They SHALL say that a mark on a file outside of the Dropbox folder is not found, that a path on two lines has a line break in a name and what to do then, and, before the commands that remove a mark, that a session which was open during the update can still run the hook until it is restarted or its plugins are reloaded.

#### Scenario: An older version marked a project

- **WHEN** the user runs the commands that the changelog and the command give
- **THEN** the marked paths are listed, and a mark is removed

##### Example: a project that version 2.1.0 marked

- **GIVEN** a home folder with a project in each Dropbox place, where `.git` and `dist` have `com.dropbox.ignored`
- **WHEN** a shell runs the commands of the two texts, with the path that they found
- **THEN** all four paths are found, and the path has no mark of either name afterwards

---
### Requirement: The program is built from the source beside it

`build.sh` SHALL build the program for Apple silicon and for Intel, for macOS 13 or later. `dropbox-ignore version` SHALL print the SHA-256 of the source file that the program was built from.

#### Scenario: The source changes

- **WHEN** `Sources/main.swift` is not the file that the program was built from
- **THEN** a test fails

##### Example: the program in the repository

- **GIVEN** the program and the source of the plugin
- **WHEN** the test compares what `dropbox-ignore version` prints with the SHA-256 of the source
- **THEN** they are the same, and the program has code for `arm64` and `x86_64`
