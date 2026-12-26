---
name: che-duckdb-mcp
description: Guide for using the che-duckdb-mcp MCP tools to search DuckDB documentation and operate local DuckDB databases. Use when user asks about DuckDB SQL syntax, DuckDB functions (read_csv, json_extract, etc.), querying local .duckdb files, or anything related to DuckDB.
allowed-tools:
  - mcp__plugin_che-duckdb-mcp_duckdb__search_docs
  - mcp__plugin_che-duckdb-mcp_duckdb__list_sections
  - mcp__plugin_che-duckdb-mcp_duckdb__get_section
  - mcp__plugin_che-duckdb-mcp_duckdb__list_functions
  - mcp__plugin_che-duckdb-mcp_duckdb__get_function_docs
  - mcp__plugin_che-duckdb-mcp_duckdb__get_sql_syntax
  - mcp__plugin_che-duckdb-mcp_duckdb__get_doc_info
  - mcp__plugin_che-duckdb-mcp_duckdb__db_list_tables
  - mcp__plugin_che-duckdb-mcp_duckdb__db_info
---

# che-duckdb-mcp — DuckDB Documentation & Local Database

14 tools split into documentation queries (8) and local database operations (6). The MCP runs the tools; this skill tells you *when* to use them vs alternatives.

Claude Code asks the user before `db_connect`, `db_query`, `db_describe`, `db_execute` and `refresh_docs`. Since server 2.5.0, `db_query` and `db_describe` only read: they run one statement, and only a query. Up to 2.3.0 the server also ran a statement behind the first one, which could drop a table even with `read_only: true` ([che-duckdb-mcp#3](https://github.com/PsychQuant/che-duckdb-mcp/issues/3)). `~/bin/CheDuckDBMCP --version` shows the installed one; a session that was open during the update keeps the old server until Claude Code is restarted.

## Decision tree: which tool for which question?

### "How do I use DuckDB function X?"

```
mcp__plugin_che-duckdb-mcp_duckdb__get_function_docs { function_name: "X" }
```

- Supports fuzzy matching: `read_csvs` → `read_csv`, `JSON_EXTRACT` → `json_extract`
- **Prefer this over WebFetch** — offline cached, Levenshtein-tolerant
- **Prefer this over Grep** — already indexed by the parser

### "What's the DuckDB SQL syntax for X?"

```
mcp__plugin_che-duckdb-mcp_duckdb__get_sql_syntax { statement: "COPY" }   # SELECT, INSERT, CREATE TABLE, etc.
```

- Use for SQL statements (SELECT, INSERT, CREATE, COPY, ATTACH, etc.)
- For general concepts ("window functions", "CTEs") use `search_docs` instead

### "Search DuckDB docs for keyword X"

```
mcp__plugin_che-duckdb-mcp_duckdb__search_docs { query: "window functions", mode: "all", limit: 10 }
```

- Uses TF-IDF ranking (not substring match) — order matters, first result is usually best
- `mode`: `title` (fastest), `content`, `all` (default)
- Results include `source` field: `llms.txt` (concise) or `duckdb-docs.md` (full); llms.txt hits get 1.5× score bonus
- **Prefer this over WebFetch duckdb.org** — offline, ranked, no network round trip

### "Show me section X of the docs"

```
mcp__plugin_che-duckdb-mcp_duckdb__list_sections [{ level: 2 }]       # browse structure
mcp__plugin_che-duckdb-mcp_duckdb__get_section { id: "..." }          # fetch by anchor id
mcp__plugin_che-duckdb-mcp_duckdb__get_section { title: "COPY" }      # fuzzy title match
```

### "List all DuckDB functions"

```
mcp__plugin_che-duckdb-mcp_duckdb__list_functions
```

### "My doc results look outdated"

```
mcp__plugin_che-duckdb-mcp_duckdb__refresh_docs        # force re-download both llms.txt + duckdb-docs.md
mcp__plugin_che-duckdb-mcp_duckdb__get_doc_info        # shows per-source lastUpdated, sectionCount, cachePath
```

Normally not needed — the MCP uses ETag/Last-Modified conditional HTTP caching, so it auto-refreshes when upstream changes.

---

## Local database operations

### "Connect to a .duckdb file"

```
mcp__plugin_che-duckdb-mcp_duckdb__db_connect { path: "/abs/path/to/file.duckdb", read_only: true }
```

- `path` omitted → in-memory database
- With `read_only: true` the file must already exist
- A file from another storage version does not open: the error starts with `Storage version mismatch:` and says what to do
- For **remote / MotherDuck cloud** databases, use `mcp-server-motherduck` instead (this MCP is local-only)

### "Run a SELECT query"

```
mcp__plugin_che-duckdb-mcp_duckdb__db_query { sql: "SELECT ...", format: "markdown", limit: 1000 }
```

- Allowed: one SELECT / WITH / FROM / VALUES / SHOW / DESCRIBE / SUMMARIZE / PIVOT … IN (…) / EXPLAIN, and the PRAGMAs that only report
- DDL / DML, and `ATTACH`, `SET`, `COPY … TO`, `nextval` → `db_execute`, which refuses everything on a connection opened with `read_only: true`. It returns no rows: to see a value, write it into a table there and read that with `db_query`
- **No memory limit** ([#7](https://github.com/PsychQuant/che-duckdb-mcp/issues/7)): a query with large intermediate results, such as `json_tree` over many large texts or a cross join, can use all the memory of the computer. Try it on a few rows first
- **Some values are missing** from the results ([#4](https://github.com/PsychQuant/che-duckdb-mcp/issues/4)): `HUGEINT` (the `sum()` of integers), lists, structs, `TIMESTAMPTZ` and others. Dates and times come as descriptions such as `Date(days: 20455)`. Cast them: `sum(x)::VARCHAR`. A `VARIANT` column ends the server
- **`format: "json"` changes values** ([#11](https://github.com/PsychQuant/che-duckdb-mcp/issues/11)): the text `00123` becomes 123, very large numbers are rounded, `NULL` columns are left out, and `inf` or `nan` ends the server. Cast such columns and use `csv` when the values must be exact; `NULL` and an empty text look the same there
- `format`: `json` (default), `markdown` (best for reading, but it can cut the end of a text with emoji or rare characters), `csv`
- Default `limit: 1000` — override explicitly if user needs full table. Only `markdown` says that there are more rows ([#19](https://github.com/PsychQuant/che-duckdb-mcp/issues/19)); with `json` and `csv`, compare with `count(*)` when as many rows come back as the limit

### "Run CREATE / INSERT / UPDATE / DELETE"

```
mcp__plugin_che-duckdb-mcp_duckdb__db_execute { sql: "CREATE TABLE ... AS SELECT ..." }
```

### "What tables are there? What's this table's schema?"

```
mcp__plugin_che-duckdb-mcp_duckdb__db_list_tables [{ include_views: true, schema: "main" }]
mcp__plugin_che-duckdb-mcp_duckdb__db_describe { table: "users" }              # by name
mcp__plugin_che-duckdb-mcp_duckdb__db_describe { query: "SELECT a+b FROM t" }  # result schema
```

### "What version / state is the DB in?"

```
mcp__plugin_che-duckdb-mcp_duckdb__db_info
```

Returns DuckDB engine version, `swiftBindingRevision` (pinned), connection path, table count, read-only state.

---

## When NOT to use this MCP

| User wants | Use instead |
|------------|-------------|
| MotherDuck cloud database | `mcp-server-motherduck` |
| Remote / S3 .duckdb files | `mcp-server-motherduck` (supports `s3://`) |
| DuckDB installation / build guide | WebFetch `duckdb.org/docs/installation` |
| Very recent DuckDB release notes (hours old) | WebFetch `github.com/duckdb/duckdb/releases` |
| Writing SQL for other dialects (Postgres, SQLite) | Don't use this — DuckDB-specific |

## Error messages to expect

**Real DuckDB errors now surface cleanly** (as of v2.0.0):

- `Binder Error: Referenced column "X" not found in FROM clause! Candidate bindings: "Y"` — typo in column name
- `Catalog Error: Table with name X does not exist! Did you mean "Y"?` — typo in table name
- `Parser Error: syntax error at or near "X"` — SQL syntax problem
- `Storage version mismatch: …` — file newer than current duckdb-swift

Previously these were all `DuckDB.DatabaseError error N` opaque strings — if you see that, the MCP binary is outdated and needs rebuild from the fix commit `a8b5a88` or later.

## Architecture notes

- MCP source: https://github.com/PsychQuant/che-duckdb-mcp
- `duckdb-swift` pinned to commit `4d9fb7c` (DuckDB v1.6.0-dev3343)
- Docs cache at `~/.cache/che-duckdb-mcp/` (llms.txt + duckdb-docs.md + cache-meta.json)
- Both documentation sources are merged into a single TF-IDF inverted index at startup
