## Problem

The first verification round of issue 171 found that the commands the SessionStart hooks print fail in three situations, and that the specification leaves out behaviour the hooks have.

- When the path of the binary contains Chinese characters, the printed command is not valid UTF-8. Read as text and run, it ends with `Illegal byte sequence` and the old version stays. The command before issue 171 worked for such a path.
- Under zsh, an interrupt or a termination signal during the download leaves the partial temporary file.
- When the latest version cannot be read, the command compares the file behind the moving `latest` address with a checksum read earlier, or claims that none is published.
- The 5-second limit of the version lookup, the path each hook updates, and the `v` of the release tag are not in the specification.

## Root Cause

`printf '%q'` of bash 3.2 escapes single bytes of a multibyte character in a UTF-8 locale and prints the others raw. zsh does not run an `EXIT` trap of a subshell that a signal ends.

## Proposed Solution

The hooks quote the path in the C locale, where every byte outside ASCII becomes an octal escape. The trap also names the three signals. A command without a version is printed without a comparison and says so. The four requirements state the limits and paths above.

## Non-Goals

- Release tags without a leading `v`: every repository of these plugins tags `v<version>`.
- A `gfh` that an earlier command already broke: it reports no version, so the hook prints no update command. The first proposal of issue 171 said that the next update repairs it, which does not hold for `gfh`.

## Success Criteria

- `python3 tests/binary-install/test_update_commands.py` passes, and its tests for a Chinese home directory, random home directories, signals and an unknown version fail on the commit before this change.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-apple-notes-mcp/hooks/check-mcp.sh
    - plugins/che-duckdb-mcp/hooks/check-duckdb.sh
    - plugins/che-things-mcp/hooks/check-mcp.sh
    - plugins/che-zotero-mcp/hooks/check-zotero.sh
    - plugins/gifthub/hooks/session-start.sh
    - tests/binary-install/test_update_commands.py
