---
description: Scan and exclude build artifacts from Dropbox sync
argument-hint: [path]
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/dropbox-ignore" *)
---

# Dropbox Ignore

Scan for build artifact directories and exclude them from Dropbox sync using `com.dropbox.ignored` xattr.

## Usage

- `/dropbox-ignore` — scan current working directory
- `/dropbox-ignore ~/Library/CloudStorage/Dropbox` — scan a specific path

## Instructions

Run the dropbox-ignore binary with the path the user gave, or `.` if they gave none. Write the path itself into the command, in single quotes and with the home directory written out, not a variable. Write a single quote in the path as `'\''`. Then the command runs without a permission prompt:

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/dropbox-ignore" '<path>'
```

Display the output to the user. If directories were newly excluded, explain what was done. If the path is not under Dropbox, inform the user.
