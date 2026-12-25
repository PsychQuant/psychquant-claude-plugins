## Why

The plugin `che-latex-mcp` is now published from the `macdoc` marketplace (PsychQuant/macdoc#258), as `docflow` has been since PsychQuant/macdoc#256. Its copy in this repository has to go, so that there is one place to change it. The specification `plugin-binary-install` names its wrapper and counts ten wrappers.

## What Changes

- The plugin and its entry in the marketplace are removed.
- The specification and the tests are about the nine wrappers that remain.
- The scenario about a latex binary in a second directory is removed. The Example "server installed elsewhere" already covers the same behavior for `agent-cacher`, the only wrapper left that has it.

## Non-Goals

- Any change to the other wrappers or to the version of a plugin.
- The copy of the plugin in PsychQuant/macdoc.

## Impact

- Affected specs: plugin-binary-install (modified)
- Affected code:
  - Modified:
    - .claude-plugin/marketplace.json
    - .claude/rules/plugin-versioning.md
    - README.md
    - tests/binary-install/test_wrappers.py
  - Removed:
    - plugins/che-latex-mcp/
