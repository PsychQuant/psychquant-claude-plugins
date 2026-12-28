## Problem

The first review of issue 264 found that a printed path can run a command. Swift takes a single quotation mark and a combining character after it for one character, so the mark was not escaped, and other people choose names in a shared folder. The same made the program miss a slash. The review also found paths that `mark` took although the preview does not list them, folders that were left out without a word, and tests that wrong programs pass.

## Root Cause

Paths were compared and split as text that people read, not as the bytes that the file system and a shell see. `mark` and `preview` had two different ideas of which paths are allowed.

## Proposed Solution

- Compare and split paths by bytes only.
- `mark` takes a path only as the preview writes it: full and without links.
- A path inside one that might be the only copy counts as such a path.
- The preview names every folder that it could not read to the end, and lists the given folder and marked folders around it.

## Non-Goals

- Protection against a program that changes the folder between the check and the write.

## Success Criteria

- A test with random names and a fixed seed, for three shells, and one test for each other finding.

## Impact

- Affected specs: dropbox-ignore (modified)
- Affected code:
  - Modified:
    - plugins/che-dropbox-ignore/Sources/main.swift
    - plugins/che-dropbox-ignore/bin/dropbox-ignore
    - plugins/che-dropbox-ignore/commands/dropbox-ignore.md
    - plugins/che-dropbox-ignore/CHANGELOG.md
    - tests/che-dropbox-ignore/test_dropbox_ignore.py
