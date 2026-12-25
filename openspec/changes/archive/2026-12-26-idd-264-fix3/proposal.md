## Problem

The third review of issue 264 found two layouts in which the preview is wrong about a mark on a Dropbox folder itself: when the place in `CloudStorage` is a link to a folder in `~/Dropbox`, that folder is listed twice and the mark on `~/Dropbox` is not listed; and when that place is a link to a folder elsewhere, the note about an old mark is missing for that folder.

## Root Cause

The folders around the given one came from two lists that can overlap. The attribute for a place was decided for paths below it, not for the place itself.

## Proposed Solution

- Walk up from the given folder to the outermost Dropbox folder.
- The place itself counts as part of the place.

## Non-Goals

- Other layouts. The review ran nine; the other eight were right.

## Success Criteria

- The tests for marked folders and for old marks have these two layouts, and fail with the program before this change.

## Impact

- Affected specs: dropbox-ignore (modified)
- Affected code:
  - Modified:
    - plugins/che-dropbox-ignore/Sources/main.swift
    - plugins/che-dropbox-ignore/bin/dropbox-ignore
    - plugins/che-dropbox-ignore/commands/dropbox-ignore.md
    - tests/che-dropbox-ignore/test_dropbox_ignore.py
