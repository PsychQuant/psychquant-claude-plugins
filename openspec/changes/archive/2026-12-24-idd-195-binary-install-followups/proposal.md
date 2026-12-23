## Problem

Four remainders of the earlier work on the installs of binaries.

- The wrapper of `che-apple-notes-mcp` takes the version of the plugin for the version of the binary. A plugin version without a release of the same number makes it install the latest release and record a version it did not install (issue 195).
- On a first install the hooks of `che-things-mcp` and `che-apple-notes-mcp` install, or print a command for, the latest release and write no record. The wrapper then downloads its own version again (issue 193).
- Without `timeout`, the limit of 2 seconds for an installed program does not reach the child processes of that program, and has no effect when the caller ignores SIGALRM (issue 194).
- The server of `agent-cacher` starts only after the wrapper has looked after the command `cacher`, which the server does not need (issue 188).

## Root Cause

- The wrapper reads `plugin.json`, while the other nine name the release in their own text.
- The hooks look the version up on their own, and only the wrapper writes the record.
- `perl` sets an alarm and is then replaced by the program: the signal reaches that one process only, and an ignored signal stays ignored across `exec`.
- The wrapper installs the two programs one after the other, and `cacher` first.

## Proposed Solution

- The wrapper of `che-apple-notes-mcp` names release 0.5.0 in its own text.
- A first install by the two hooks reads the version in the text of the wrapper, installs it and records it after the rename.
- `perl` stays as the leader of a process group of its own, starts the program in it, and its own handler of the alarm ends the group.
- The wrapper installs the server first, starts the install of `cacher` in the background, and starts the server. A lock on `~/bin` keeps a second session from doing the same at the same time.

## Non-Goals

- A hook that offers an update offers the latest release, as before, and writes no record.
- The two programs of `agent-cacher` stay in one plugin, and a failed download of `cacher` is reported only on standard error, as before.
- Version numbers of plugins, the marketplace and releases do not change.

## Success Criteria

- The tests in `tests/binary-install` pass, and the new ones fail on the commit before.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/agent-cacher/bin/cacher-mcp-wrapper.sh
    - plugins/che-apple-notes-mcp/bin/che-apple-notes-mcp-wrapper.sh
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
    - plugins/che-duckdb-mcp/hooks/check-duckdb.sh
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - tests/binary-install/test_update_commands.py
    - tests/binary-install/test_wrappers.py
    - .claude/rules/plugin-versioning.md
