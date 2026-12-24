## Why

macOS checks a permission for the responsible process of a program. The skill `tcc-diagnose` infers the host from the chain of parent processes, which names the wrong program in a background session, and it stops at Accessibility and Full Disk Access, the two permissions that are missing there.

## What Changes

- A script of the plugin `mcp-tcc` measures the responsible process. It only reads. `tcc-diagnose` uses it first; the parent chain is an aid, and the fallback when nothing can be measured.
- Accessibility and Full Disk Access become part of the scope, only for what has evidence: which program to authorize, and self-disclaim.
- `tcc-instrument` says when and how a server makes itself its own responsible process.
- The evidence table holds the measurements, and says what nobody has seen.

## Non-Goals

- Changing or resetting any permission.
- Info.plist keys, entitlements and log lines for the two new permissions: there is no evidence.
- A new plugin version, and the description in the marketplace.

## Capabilities

### New Capabilities

- `mcp-tcc-responsible-process`: how the plugin finds the program that macOS checks, and how its claims lead to their evidence.

### Modified Capabilities

(none)

## Impact

- Affected specs: mcp-tcc-responsible-process (new)
- Affected code:
  - New:
    - plugins/mcp-tcc/scripts/responsible-process.swift
    - tests/mcp-tcc/test_tcc.py
  - Modified:
    - plugins/mcp-tcc/skills/tcc-diagnose/SKILL.md
    - plugins/mcp-tcc/skills/tcc-instrument/SKILL.md
    - plugins/mcp-tcc/references/evidence.md
    - plugins/mcp-tcc/README.md
    - plugins/mcp-tcc/CLAUDE.md
    - plugins/mcp-tcc/CHANGELOG.md
