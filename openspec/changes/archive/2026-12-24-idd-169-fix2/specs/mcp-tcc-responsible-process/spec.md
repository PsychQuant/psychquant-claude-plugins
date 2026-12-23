## MODIFIED Requirements

### Requirement: The advice keeps to its conditions

The skills SHALL give this advice, each with its row of the table:

- An error text of a server names the responsible process that it measured, or says that it could not measure, and does not name a fixed program such as a terminal.
- A dialog appears only in the foreground. The one exception that somebody has seen is EventKit in a background session, for a server that is its own responsible process.
- On macOS 27 an executable without an app bundle cannot be added by hand to the list for Accessibility.
- A permission that is given to a host also serves the other programs that the host is responsible for.
- At start, a server uses its own permission only when that of the host is not enough. For its command `--setup`, it uses its own whatever the host has, unless the user turned that off. It has a Developer ID signature with the hardened runtime before it does either.

The skills SHALL NOT send Accessibility or Full Disk Access to the steps about Info.plist, entitlements, signatures and log lines.

No executable check: these are texts for a reader; whether they say the right thing is decided by reading them against the table.
