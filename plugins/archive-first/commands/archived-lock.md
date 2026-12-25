---
description: Enable archive protection (PreToolUse hooks block destructive commands on archive/ and archived/)
---

# Archive-First: Lock

Enable the PreToolUse hooks that block destructive commands on `archive/` and `archived/` paths.

## Steps

1. Remove the disabled flag:
   ```bash
   rm -f ~/.cache/archive-first/disabled
   ```

2. Confirm to the user that protection is active.
