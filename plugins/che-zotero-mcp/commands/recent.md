---
name: recent
description: Show recently added items in Zotero library
allowed-tools:
  - mcp__plugin_che-zotero-mcp_zotero__zotero_get_recent
  - mcp__plugin_che-zotero-mcp_zotero__zotero_get_metadata
  - mcp__plugin_che-zotero-mcp_zotero__zotero_get_collections
---

# Recent Items

1. Use `zotero_get_recent` to fetch latest 10 items
2. Display: title, authors, year, collection, date added
3. Group by collection if multiple collections present
