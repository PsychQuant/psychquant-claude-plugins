---
description: List build output in a Dropbox folder, and stop syncing the paths that the user chooses
argument-hint: [folder]
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/dropbox-ignore" preview *)
---

# Dropbox Ignore

Show the user which build output is in a Dropbox folder. Mark only the paths that the user then agrees to.

A mark is an attribute that tells Dropbox not to sync a path. According to the [help page of Dropbox](https://help.dropbox.com/sync/ignored-files), the copy on this Mac stays, and **Dropbox deletes the copy on dropbox.com and on the user's other devices**.

## 1. List

Run the preview with the folder the user gave, or `.` if they gave none. It changes nothing. Write the path itself into the command, in single quotes and with the home directory written out, not a variable. Write a single quote in the path as `'\''`. Then the command runs without a permission prompt:

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/dropbox-ignore" preview '<folder>'
```

If the folder is not in `~/Library/CloudStorage/Dropbox` or `~/Dropbox`, tell the user and stop. In a large folder the preview reads every subfolder; for the whole Dropbox folder, ask for a project folder first.

## 2. Ask

Show the user, in this order:

1. What a mark does: Dropbox deletes the copy on dropbox.com and on the other devices. A device that needs the folder no longer has it.
2. The paths under "Usually made again by a tool". Propose these.
3. The paths under "Might be the only copy", each with its reason. **Do not propose these and do not select them.** Say that the user can name single ones.
4. How to undo a mark (below).
5. What is not known: nobody has tested the marks in a real Dropbox folder with this plugin. The page also says that files that are online-only, and folders that contain them, cannot be ignored, and that team accounts do not have this feature.

Then ask which paths to mark, and wait for the answer. A request to run this command is not yet an agreement: the user had not seen the list.

## 3. Mark

Run `mark` with exactly the paths that the user agreed to, each as the preview wrote it. Add `--only-copy-ok` only when the user named a path of the second group. Claude Code may ask for permission.

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/dropbox-ignore" mark '<path>' '<path>'
```

When one path fails the check, nothing is marked. Show the user what was marked and the commands to undo it.

## Undo a mark

Remove the attribute that the path has. The preview lists it under "Already marked". Dropbox then syncs the copy on this Mac again. Ask the user before you run these:

```bash
/usr/bin/xattr -d com.dropbox.ignored '<path>'
/usr/bin/xattr -d 'com.apple.fileprovider.ignore#P' '<path>'
```

## Marks of version 2.1.0 and earlier

Those versions marked every path with one of these names at once and did not list them: `.git`, `.build`, `.swiftpm`, `node_modules`, `.next`, `.nuxt`, `dist`, `.cache`, `__pycache__`, `.venv`, `venv`, `.tox`, `target`, `Pods`, `.gradle`, `.dart_tool`, `.pub-cache`, `xcuserdata`, folders that end with `.xcodeproj`, `.xcworkspace` or `.dSYM`, files that end with `.profraw` or `.profdata`, and `build` beside a `package.json` or `CMakeLists.txt`. A copy that was installed new since 2026-03-14 did this at each start of Claude Code, in the folder where it started.

When the user asks what was marked, find it with this command. It only reads, and can take minutes. A message that one of the two folders does not exist is normal:

```bash
/usr/bin/find -H ~/Dropbox ~/Library/CloudStorage/Dropbox -xattrname com.dropbox.ignored
```

Show the list, and undo the marks that the user names.
