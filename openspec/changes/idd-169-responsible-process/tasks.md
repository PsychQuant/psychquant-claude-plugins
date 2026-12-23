## 1. Tests

- [x] 1.1 `tests/mcp-tcc/test_tcc.py` covers every Example of `mcp-tcc-responsible-process`; verified by running it, and by changing the script and the table and seeing it fail.

## 2. Measure

- [x] 2.1 The responsible process is measured: `scripts/responsible-process.swift` prints it for each process number; verified by the tests of `ResponsibleProcess` and by running it on MCP servers in use, which only reads.
- [x] 2.2 `tcc-diagnose` measures first in Step 2, and uses the parent chain as an aid and a fallback; verified by reading the skill against the requirement.

## 3. Scope and evidence

- [x] 3.1 Claims lead to their evidence: rows E44 to E53 hold the measurements and mark what is inferred; verified by the tests of `Evidence` and by comparing each row with its source.
- [x] 3.2 Accessibility and Full Disk Access are in the scope of both skills, the README and the CLAUDE.md, only for the parts that have evidence; `tcc-instrument` describes self-disclaim with its conditions, its cost and what is not verified; verified by reading them against the requirement.
