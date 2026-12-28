## Problem

The second review of issue 264 found no defect of medium severity or more. It found that the preview is silent about a mark on the given folder when the name of that folder is in no list, that the reason beside a path makes it unclear where the path ends, and some sentences in the documents that are not exact.

## Root Cause

The preview looked for marks only on the names that it can mark. The documents were written before the behavior was final.

## Proposed Solution

- Each path is alone on its line; the reason or the attribute is on the line below it.
- A mark on the given folder, on a folder around it, or on the Dropbox folder is shown whatever its name is, once.
- When a folder could not be read, the preview does not say without a condition that nothing was found.
- The documents say how to write a path in the undo commands, what the find command does not find, and that other devices lose the path too.

## Non-Goals

- Hard links that are already marked in the preview: the preview lists only what it can mark, and the find command shows them.

## Success Criteria

- The tests of the preview check these points, and fail when a path is listed twice.

## Impact

- Affected specs: dropbox-ignore (modified)
- Affected code:
  - Modified:
    - plugins/che-dropbox-ignore/Sources/main.swift
    - plugins/che-dropbox-ignore/bin/dropbox-ignore
    - plugins/che-dropbox-ignore/commands/dropbox-ignore.md
    - plugins/che-dropbox-ignore/CHANGELOG.md
    - tests/che-dropbox-ignore/test_dropbox_ignore.py
