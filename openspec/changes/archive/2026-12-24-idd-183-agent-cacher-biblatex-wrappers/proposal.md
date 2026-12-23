## Problem

Two wrappers were left out when the other eight got their shared install functions, and the tests of those functions miss two mistakes.

- When an update cannot be downloaded, the wrapper of `agent-cacher` ends with status 1 although the old server is still there, and that of `che-biblatex-mcp` starts the old one without a reason (issue 183).
- `agent-cacher` installs the page of a network that answers every request itself. Neither of the two compares a checksum. A session that was open during an update puts the old binary back (issue 183).
- The tests pass when a printed command no longer looks at the exit status of `curl`, and when a command or a wrapper accepts a text that has `#!` after its first character (issue 185).

## Root Cause

The two wrappers were written on their own: `agent-cacher` has two programs, and the repository of `che-biblatex-mcp` was private at first. The stand-in for `curl` reports status 000 for a transfer that stopped, where `curl` reports 200, and that test always had a published checksum.

## Proposed Solution

- Both wrappers carry the shared install functions, unchanged. The one of `agent-cacher` uses them for each of its programs, and starts the server also without the command.
- The wrapper of `che-biblatex-mcp` names the release of its binary, as those of the other plugins with numbers of their own do, because the plugin gets new versions without a new release of the binary.
- The stand-in reports status 200 before it stops. The tests have a stopped transfer without a checksum, and a text with `#!` after its first character.

## Non-Goals

- The shared functions, the other eight wrappers and the hooks do not change.
- Version numbers of plugins, the marketplace and releases do not change.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` and `python3 tests/binary-install/test_update_commands.py` pass, and the tests of the two wrappers fail on the commit before.
- The tests fail when a wrapper or a hook ignores the exit status of `curl`, or takes `#!` after the first character for a program.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/agent-cacher/bin/cacher-mcp-wrapper.sh
    - plugins/che-biblatex-mcp/bin/che-biblatex-mcp-wrapper.sh
    - tests/binary-install/test_update_commands.py
    - tests/binary-install/test_wrappers.py
    - .claude/rules/plugin-versioning.md
