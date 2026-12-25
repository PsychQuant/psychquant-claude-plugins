## MODIFIED Requirements

### Requirement: The preview shows what a mark would do

`preview` SHALL take one folder, or none for the current one, and SHALL list it and each path below it that has one of these names, in groups:

- *usually made again by a tool*: the folders `node_modules`, `.build`, `.next`, `.nuxt`, `.cache`, `__pycache__`, `.venv`, `.tox`, `.gradle`, `.dart_tool`, `.pub-cache`, and the files that end with `.profraw` or `.profdata` and have no second name (hard link)
- *might be the only copy*: the folders `.git`, `.swiftpm`, `dist`, `target`, `Pods`, `venv`, `xcuserdata`, the folders that end with `.xcodeproj`, `.xcworkspace` or `.dSYM`, `build` when `package.json` or `CMakeLists.txt` is beside it, and a path of the first group that is inside one of these. Each one SHALL have the reason on the line below it, and the group SHALL say that it is not selected
- *already marked*: a path of either group that has one of the two attributes, with the attributes that it has on the line below it. It is not in the other two groups. The given folder, each folder around it and the Dropbox folder are here too when they are marked, whatever their names are, each one once

The preview SHALL say that nothing was changed, that Dropbox deletes the copy on its server and on the other devices when a path is marked, and how to undo a mark. It SHALL say that the effect was not tested. It SHALL NOT look inside a path that it lists, except the given folder, and SHALL NOT follow a link. A folder that it cannot read to the end, also because a path in it is too long, SHALL be named, and then the preview SHALL NOT say that nothing was found without saying that this is only about what it could read. Every path SHALL be alone on one line, in a form that a shell reads as that path, whatever characters are in it: other people choose names in a shared folder, and the line ends up in a shell.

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

- **GIVEN** a project folder `p` and the Dropbox folder, both with a mark, also when `~/Dropbox` is a link to the folder in `CloudStorage`
- **WHEN** the preview gets the Dropbox folder, `p`, or a folder in `p`
- **THEN** each of the two that is the given folder or around it is among the marked ones, once

#### Scenario: The folder is not in Dropbox

- **WHEN** the preview gets a folder outside of the Dropbox folder, or a path that is no folder
- **THEN** it says so on stderr and exits with 1

##### Example: outside

- **GIVEN** a folder beside the Dropbox folder, a folder whose name only starts with `Dropbox`, a link in Dropbox to a folder outside, and a path that does not exist
- **WHEN** the preview gets each of them
- **THEN** it exits with 1 and lists nothing

### Requirement: Marks of older versions can be found and removed

The changelog of the version that removes the hook and the text of `/dropbox-ignore` SHALL say which names older versions marked, also through a link, and give the command that finds the marks in the Dropbox folder and the commands that remove them, with how to write a path in them. They SHALL say that a mark on a file outside of the Dropbox folder is not found.

#### Scenario: An older version marked a project

- **WHEN** the user runs the commands that the changelog and the command give
- **THEN** the marked paths are listed, and a mark is removed

##### Example: a project that version 2.1.0 marked

- **GIVEN** a home folder with a project in each Dropbox place, where `.git` and `dist` have `com.dropbox.ignored`
- **WHEN** a shell runs the commands of the two texts, with the path that they found
- **THEN** all four paths are found, and the path has no mark of either name afterwards
