## Problem

The spec says that no skill pre-approves writing. It covers only four tools: a rule for an MCP server can include a tool that writes files, such as the one of `che-duckdb-mcp` (#226). Nothing checks the form of a rule that somebody adds to the list.

## Root Cause

The sentence was wider than the test.

## Proposed Solution

- The spec names the four tools, and the spec for the tools of MCP servers.
- The test accepts only `Edit(path)` with a path in the list.

## Success Criteria

- The spec says what the test checks.

## Impact

- Affected specs: skill-bash-preapproval (modified)
- Affected code:
  - Modified:
    - tests/repo/test_allowed_tools.py
