## MODIFIED Requirements

### Requirement: Each project has its own task

The name of the task SHALL come from the full path of the project as the system names it, as the name of the lock does, and SHALL not show the name of the folder. Two projects in folders with the same name SHALL have a task each, and `status` and `uninstall` SHALL speak of the task of the given project only.

The task SHALL check the folder to work in that its plist holds, whatever the environment of launchd says. The plist, the log and the notification SHALL name the folder of the project as the system does: not a link to it, which can lead to another project later, and not in the letter case that a person typed.

Older versions named the task after the folder. `inbox-install.sh` SHALL tell whose such a task is by the folder to work in that its plist holds, never by its name, and SHALL take a task for one of these only when it starts a script with the name `inbox-daemon.sh` and its label is the name of its plist. The old name of a project is the one for the path that the person gives, because an older version named the task after a link too:

| the plist names | what the script does with the task |
|---|---|
| this project, also through a link | `status` shows it and says to install again; `install` removes it, but only after launchd took the new one, and leaves no plist of the new one when launchd refuses; `uninstall` removes it |
| another project | leaves it, and when it has the name that this project had, says so with the folder |
| nothing that the script can read, no absolute path, a folder with a NUL in it, or another program; or the plist is gone and launchd still has the task | when it has the name that this project had, leaves it, says that it cannot read whose it is, and prints the commands that remove it. When the plist is gone and another plist gives a task this name, says which plist it is and that the task may be the one of that plist, and prints no command |
| anything, but gives the task a label that is not the name of the plist | when the plist has the name that this project had, leaves it, says which label it gives, and prints the commands that remove the task with that label and the plist. When launchd has a task with the name of the plist, because the label was changed after it took the plist, the command names that task, and the one with the label only when launchd has it too |
| a folder that does not exist | leaves it, says so with the folder, and prints the commands that remove it |

A plist whose label is its own name owns the task with that name, also when there is a copy of it under another name. In every other case no command that the script prints SHALL remove the present task of this project, a task whose label another plist gives, or one whose name another plist has. When launchd has the task that the plist names and the printed commands leave it, the script SHALL say so. A disk of macOS finds a file also in other letter case and in another Unicode form; a plist that the script finds in this way is the plist itself, not another one.

launchd knows a task by its label, not by the name of the plist. No command that the script prints SHALL name a label that is empty or holds a slash, because `launchctl` would take it for something else than this task; for such a plist the script SHALL say that it cannot read whose it is.

When the script cannot read the plists to the end, it SHALL say so, do nothing, and end with an error. It SHALL NOT open what is no regular file.

The script SHALL say that a task is removed only when launchd does not have it any more. When launchd keeps it, the script SHALL say so, leave the plist, print the command that shows the reason, and end with an error. What it says SHALL be the same in every locale.

A name in the output, of a task, a folder or a file, SHALL be on one line: each control character and line break in it is printed as a space. The commands keep the name as it is, in a form that a shell reads as that name. What `launchctl list` prints about a task is passed on as it is.

#### Scenario: Two projects have the same name

- **WHEN** a person installs the background check for both
- **THEN** both are checked

##### Example: each has its task

- **GIVEN** two projects in folders with the same name, and one whose name has 255 bytes
- **WHEN** a person installs the task for all three, installs the first again through a symbolic link and with its path in other letter case, and then removes it
- **THEN** there are three tasks, each for its own project and with its folder, not the link, until the first is removed; `status` says that it is not installed, and that the second still is

#### Scenario: A task has an old name

- **WHEN** a person runs `inbox-install.sh` for a project after an update of the plugin
- **THEN** an old task whose plist names this project is replaced, so that one is left, and no project loses its task to another

##### Example: task of this project

- **GIVEN** a task that an older version installed for this project, or for a symbolic link to it
- **WHEN** a person asks for the state, installs the task while launchd refuses it, installs it again, and removes it; and, from the start, removes it at once
- **THEN** the state says that a task is installed, names it and says to install again; the old task is the only one, with the only plist, while launchd refuses the new one, and is gone when the new one is there; the removal leaves no task

##### Example: task that is not touched

- **GIVEN** a task with the old name of this project whose plist names another project, is broken, is a list, holds a number or a relative path as the folder, starts another program, or has a label that is empty, holds a slash or is a number; or a task for this project that a person made, with a name of its own and another program
- **WHEN** a person asks for the state, installs the task, asks again and removes it, in the locale ISO 8859-1
- **THEN** the old task and its plist are as before, and the output says each time which task with the old name it left and why, with commands that name this task only, and nothing about the one that a person made; the state counts the task of this project only

##### Example: another label in the plist

- **GIVEN** a plist with the old name of this project whose label is another one: one that nothing else has and that holds spaces, `$(…)` and a Chinese character, that of the task of another project, or that of the present task of this project
- **WHEN** a person asks for the state, removes the task, installs it and asks again, in the locale ISO 8859-1, and then runs the printed commands
- **THEN** the output names the plist and the label each time and the plist is as before; after the commands the plist and the task with the first label are gone, and the tasks of both projects are still there

##### Example: task that launchd keeps

- **GIVEN** a task that an older version installed for this project, and a launchd that does not end any task
- **WHEN** a person removes it, installs the task twice and removes it again
- **THEN** each command says that launchd keeps the task and ends with an error, and no plist of a loaded task is deleted; when launchd ends tasks again, the next `install` leaves the new one only

##### Example: plist of the task is gone

- **GIVEN** a task with the old name of this project, or named after a symbolic link to it, that launchd still has, and whose plist somebody deleted
- **WHEN** a person asks for the state, installs the task and removes it, with the path of the project or that of the link
- **THEN** the output names the old task each time and says that it left it, and the printed command removes it

##### Example: folder of the project is gone

- **GIVEN** a task under a present name and one under an old name, both for folders that do not exist any more, one of them with an apostrophe in its name
- **WHEN** a person asks for the state of another project and installs it
- **THEN** both tasks are still there, the output names them and their folders, and the printed commands remove these two only

##### Example: a folder with a NUL

- **GIVEN** a binary plist with the old name of this project, or with a name of its own, whose folder holds a NUL, and after it text that names the task of another project
- **WHEN** a person asks for the state, installs the task and removes it
- **THEN** the output says each time that it cannot read whose the old task is, with commands that name this task only, and nothing about the one with a name of its own; all tasks but the present one are as before

##### Example: a label that finds its own plist

- **GIVEN** a plist with the old name of a project whose label differs only in letter case, or only in the Unicode form of `é`, and launchd with the task of that label
- **WHEN** a person asks for the state and runs the printed commands
- **THEN** they name that label and the plist, and both are gone

##### Example: a label that was changed later

- **GIVEN** a task with the old name of this project that launchd has, and whose plist somebody then gave another label: a new one, that of the task of another project, or that of the present task of this project
- **WHEN** a person asks for the state, installs the task and asks again, and then runs the printed commands
- **THEN** they name the task that launchd has and the plist, and the task with the new label too when launchd has both; these are gone, and the tasks of both projects are still there

##### Example: two plists with the labels of each other

- **GIVEN** a plist with the old name of this project and another plist, each with the name of the other one as its label, and launchd with both tasks
- **WHEN** a person asks for the state, runs the printed command, and then asks again, installs the task and removes it
- **THEN** the only printed command deletes the first plist, and the output says that the task stays; after it no command is printed, the output names the plist that gives a task this name, and both tasks are still there

##### Example: a plist that cannot be read, and another with its name

- **GIVEN** a broken plist with the old name of this project, and another plist that gives its task this name, with and without the task in launchd
- **WHEN** a person asks for the state
- **THEN** the only printed command deletes the broken plist, and the output says that the task stays only when launchd has it

##### Example: a copy of the plist

- **GIVEN** a plist with the old name of this project that cannot be read as one of ours, or one for a folder that is gone, and a copy of it with another name
- **WHEN** a person asks for the state and runs the printed commands
- **THEN** the task and its plist are gone, and the copy is still there

##### Example: the tasks cannot be read to the end

- **GIVEN** a task with the old name of this project, a pipe whose name ends with `.plist`, and then a `python3` that fails
- **WHEN** a person asks for the state, and with the failing `python3` asks for the state, installs the task and removes it
- **THEN** the pipe does not stop the script; with the failing `python3` each command says that it could not read the tasks, ends with an error, and changes nothing

##### Example: names with line breaks

- **GIVEN** a label, a folder of another project, a folder that is gone, the project itself and its log, whose names hold a line break and after it text that looks like a command of the script, and other control characters
- **WHEN** a person asks for the state, installs the task and removes it
- **THEN** no control character other than the line breaks of the script is in the output, a space is in the place of each, and the only commands in it are those of the script
