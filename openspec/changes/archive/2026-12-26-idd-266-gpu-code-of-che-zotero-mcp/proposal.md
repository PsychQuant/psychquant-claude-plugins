## Why

Semantic search of `che-zotero-mcp` needs `mlx.metallib`, the GPU code of MLX, beside its server. Without that file the first use of the GPU ends the whole server. The wrapper installed only the server, so a person who had no other program with that file could not use it. Release 1.18.0 has the file as an asset of its own. Other programs in `~/bin` look for a file of the same name, so the wrapper cannot simply install its own over it.

## What Changes

- The wrapper of `che-zotero-mcp` installs release 1.18.0.
- It downloads `mlx.metallib` from the same release when `~/bin` has no such file, and checks it against the SHA-256 that the wrapper names.
- It never replaces a file or a link that is there, and it starts the server also when it could not install the file.

## Non-Goals

- Replacing an `mlx.metallib` that belongs to another version of MLX: the wrapper cannot know which program needs it.
- Making semantic search work with the default model of the server, which cannot be loaded yet (PsychQuant/che-zotero-mcp#35).

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `plugin-binary-install`: a new requirement for the second file of `che-zotero-mcp`, and the Examples about all wrappers say that the file is there.

## Impact

- Affected specs: plugin-binary-install (modified)
- Affected code:
  - Modified:
    - plugins/che-zotero-mcp/bin/che-zotero-mcp-wrapper.sh
    - plugins/che-zotero-mcp/.claude-plugin/plugin.json
    - plugins/che-zotero-mcp/CHANGELOG.md
    - .claude-plugin/marketplace.json
    - tests/binary-install/test_wrappers.py
    - tests/binary-install/test_update_commands.py
