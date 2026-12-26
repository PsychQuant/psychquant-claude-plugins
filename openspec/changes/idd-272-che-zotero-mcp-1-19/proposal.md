## Why

Two calls at the same time often end the server of `che-zotero-mcp` 1.17.2 and 1.18.0, and semantic search cannot be used in them. Release 1.19.0 fixes both. People who installed the plugin get it only when the wrapper names it.

## What Changes

- The wrapper of `che-zotero-mcp` installs release 1.19.0. The file `mlx.metallib` of that release is the same as in 1.18.0.
- The warning about a missing `mlx.metallib` no longer says that `zotero_build_index` ends the server, because 1.19.0 returns an error instead.
- The skill says that the first index downloads the model, and when the index has to be built again.

## Non-Goals

- Replacing an `mlx.metallib` that is there already.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `plugin-binary-install`: what happens without the second file of `che-zotero-mcp`.

## Impact

- Affected specs: plugin-binary-install (modified)
- Affected code:
  - Modified:
    - plugins/che-zotero-mcp/bin/che-zotero-mcp-wrapper.sh
    - plugins/che-zotero-mcp/skills/che-zotero-mcp/SKILL.md
    - plugins/che-zotero-mcp/.claude-plugin/plugin.json
    - plugins/che-zotero-mcp/CHANGELOG.md
    - .claude-plugin/marketplace.json
