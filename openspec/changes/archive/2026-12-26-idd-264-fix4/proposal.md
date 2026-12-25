## Problem

The devil's advocate in the review of issue 264 found that a person who follows the changelog can lose the result: a session of Claude Code that was open during the update still runs the old hook and marks everything again. Nothing told the user that what is moved into a marked folder later is deleted from Dropbox too. A wrong program that checks nothing when it gets `--only-copy-ok` passed all tests.

## Root Cause

The documents spoke of the new version only, not of the time between the update and the next start. The list of consequences was taken from the main part of the help page, not from its questions and answers. The refused paths were tested without the flag only.

## Proposed Solution

- The changelog and the command say to restart open sessions or to reload the plugins first.
- The program, the command and the changelog say what happens to things that are moved into a marked folder.
- The test gives each refused path with the flag too.

## Non-Goals

- Finding out whether a file is only online. The help page says that such files cannot be ignored; the program says so too.

## Success Criteria

- The wrong program fails the tests, and the texts name the points above.

## Impact

- Affected specs: dropbox-ignore (modified)
- Affected code:
  - Modified:
    - plugins/che-dropbox-ignore/Sources/main.swift
    - plugins/che-dropbox-ignore/bin/dropbox-ignore
    - plugins/che-dropbox-ignore/commands/dropbox-ignore.md
    - plugins/che-dropbox-ignore/CHANGELOG.md
    - tests/che-dropbox-ignore/test_dropbox_ignore.py
