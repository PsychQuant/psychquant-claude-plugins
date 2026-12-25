## Problem

Five reviewed tools of `che-zotero-mcp` do more than add. `zotero_add_to_collection` sends the whole list of collections of an item, taken from a local database that can be old, so the item can leave another collection. `zotero_build_index` writes the index anew, and the three tools that add to the graph write its file anew.

## Root Cause

The review read the descriptions of the tools, and these leave it out.

## Proposed Solution

- Take the five out of the list, the skill and the command `add-doi`. The other tools in the list were compared with the code of their servers.
- The list says that the code of the server counts.

## Success Criteria

- The test names the five in the files before this change.

## Impact

- Affected specs: skill-files (modified)
- Affected code:
  - Modified:
    - tests/repo/test_skills.py
    - plugins/che-zotero-mcp
