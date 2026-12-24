## MODIFIED Requirements

### Requirement: Each project has its own task

The name of the task SHALL come from the full path of the project as the system names it, as the name of the lock does, and SHALL not show the name of the folder. Two projects in folders with the same name SHALL have a task each, and `status` and `uninstall` SHALL speak of the task of the given project only.

The task SHALL check the folder to work in that its plist holds, whatever the environment of launchd says. The plist, the log and the notification SHALL name the folder of the project as the system does: not a link to it, which can lead to another project later, and not in the letter case that a person typed.

Older versions named the task after the folder. `inbox-install.sh` SHALL tell whose such a task is by the folder to work in that its plist holds, never by its name, and SHALL take a task for one of these only when it starts a script with the name `inbox-daemon.sh` and its label is the name of its plist. The old name of a project is the one for the path that the person gives, because an older version named the task after a link too:

| the plist names | what the script does with the task |
|---|---|
| this project, also through a link | `status` shows it and says to install again; `install` removes it, but only after launchd took the new one, and leaves no plist of the new one when launchd refuses; `uninstall` removes it |
| another project | leaves it, and when it has the name that this project had, says so with the folder |
| nothing that the script can read, no absolute path, another program or another label; or the plist is gone and launchd still has the task | when it has the name that this project had, leaves it, says that it cannot read whose it is, and prints the commands that remove it |
| a folder that does not exist | leaves it, says so with the folder, and prints the commands that remove it |

The script SHALL say that a task is removed only when launchd does not have it any more. When launchd keeps it, the script SHALL say so, leave the plist, print the command that shows the reason, and end with an error. What it says SHALL be the same in every locale.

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

- **GIVEN** a task with the old name of this project whose plist names another project, is broken, is a list, holds a number or a relative path as the folder, starts another program, or has another label; or a task for this project that a person made, with a name of its own and another program
- **WHEN** a person asks for the state, installs the task, asks again and removes it, in the locale ISO 8859-1
- **THEN** the old task and its plist are as before, and the output says each time which task with the old name it left and why, and nothing about the one that a person made; the state counts the task of this project only

##### Example: task that launchd keeps

- **GIVEN** a task that an older version installed for this project, and a launchd that does not end any task
- **WHEN** a person removes it, installs the task twice and removes it again
- **THEN** each command says that launchd keeps the task and ends with an error, and no plist of a loaded task is deleted; when launchd ends tasks again, the next `install` leaves the new one only

##### Example: plist of the task is gone

- **GIVEN** a task with the old name of this project that launchd still has, and whose plist somebody deleted
- **WHEN** a person asks for the state, installs the task and removes it
- **THEN** the output names the old task each time and says that it left it, and the printed command removes it

##### Example: folder of the project is gone

- **GIVEN** a task under a present name and one under an old name, both for folders that do not exist any more, one of them with an apostrophe in its name
- **WHEN** a person asks for the state of another project and installs it
- **THEN** both tasks are still there, the output names them and their folders, and the printed commands remove these two only
