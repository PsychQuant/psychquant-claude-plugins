## Why

`che-biblatex-mcp` keeps a server running in every session, and it is rarely called. `macdoc bib` now checks and corrects `.bib` files with the same library (PsychQuant/macdoc#379), and runs only when it is needed. The specification `plugin-binary-install` names the wrapper of the plugin and counts nine wrappers.

## What Changes

- The plugin moves to `archive/`, and its entry in the marketplace is removed. `renames` says that it is gone.
- `archived/` is now called `archive/`.
- The specification and the tests are about the eight wrappers that remain.

## Non-Goals

- Any change to the other wrappers or to the version of a plugin.
- The commands of macdoc.

## Impact

- Affected specs: plugin-binary-install (modified)
- Affected code:
  - Modified: .claude-plugin/marketplace.json, .claude/rules/plugin-versioning.md, MARKETPLACES.md, README.md, tests/binary-install/test_wrappers.py
  - Moved: plugins/che-biblatex-mcp/, archived/
