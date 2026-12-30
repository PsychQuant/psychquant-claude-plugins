# che-duckdb-mcp

**DuckDB MCP Server (Swift)** — 整合 DuckDB 文檔查詢與本地資料庫操作。

## 功能概覽

14 個工具 = 8 文檔 + 6 資料庫。

### 文檔工具 (8 個) — v2.0.0 全面升級

| 工具 | 功能 |
|------|------|
| `search_docs` | **TF-IDF** 加權搜尋 + llms.txt 優先（多來源合併） |
| `list_sections` | 列出文檔章節 |
| `get_section` | 取得章節內容 |
| `get_function_docs` | 查詢函數文檔（**Levenshtein fuzzy matching**） |
| `list_functions` | 列出所有函數 |
| `get_sql_syntax` | 查詢 SQL 語法 |
| `refresh_docs` | 強制更新文檔 |
| `get_doc_info` | 取得兩個來源的快取資訊 |

### 資料庫工具 (6 個)

| 工具 | 功能 |
|------|------|
| `db_connect` | 連接資料庫（記憶體或檔案，自動檢查 storage version） |
| `db_query` | 執行一個 SELECT 查詢，只讀（錯誤訊息含 DuckDB 原始內容） |
| `db_execute` | 執行 DDL/DML 語句 |
| `db_list_tables` | 列出表格和視圖 |
| `db_describe` | 描述表格或查詢結構 |
| `db_info` | 取得資料庫資訊（含 duckdb-swift pinned revision） |

## 安裝

### 方式 1：Plugin 安裝（推薦，自動下載 binary）

```
/plugin install che-duckdb-mcp@psychquant-claude-plugins
```

首次使用時 `bin/che-duckdb-mcp-wrapper.sh` 會自動從 [PsychQuant/che-duckdb-mcp releases](https://github.com/PsychQuant/che-duckdb-mcp/releases) 下載 `CheDuckDBMCP` binary 到 `~/bin/`。

### 方式 2：從原始碼編譯

```bash
git clone https://github.com/PsychQuant/che-duckdb-mcp.git
cd che-duckdb-mcp
swift build -c release
mkdir -p ~/bin
cp .build/release/CheDuckDBMCP ~/bin/CheDuckDBMCP.new && mv -f ~/bin/CheDuckDBMCP.new ~/bin/CheDuckDBMCP
```

先複製成新檔再換上，不要直接覆寫 `~/bin/CheDuckDBMCP`：舊版還在執行時就地覆寫，macOS 會終止之後從這個檔案啟動的 server。

接著把版本寫進記錄檔，再 `/plugin install`。沒有這個檔時，wrapper 會下載 release 的 binary 換掉自己編的：

```bash
~/bin/CheDuckDBMCP --version | awk '{print $2}' > ~/bin/.CheDuckDBMCP.version
```

## Version History

| Version | Date | Changes |
|---------|------|---------|
| v2.5.0 | 2026-12-26 | **請更新**：以前唯讀連線仍能刪資料表。`db_query`、`db_describe` 現在只讀；唯讀開檔時檔案要已經存在；`ATTACH`、`SET` 這類指令改用 `db_execute` |
| v2.2.1 | 2026-04-22 | Wrapper auto-download now version-aware (re-downloads `~/bin/CheDuckDBMCP` when binary lags upstream) |
| v2.2.0 | 2026-04-14 | SessionStart hook for binary version check + MCP server key rename for namespace consistency |
| v2.1.1 | 2026-04-14 | Rename MCP server to `che-duckdb-mcp` for namespace unification across plugin / wrapper / settings |
| v2.1.0 | 2026-04-14 | Add `che-duckdb-mcp` guidance Skill — auto-loads when conversation mentions DuckDB / SQL queries / 文檔 |
| v2.0.0 | 2026-04-14 | TF-IDF search engine + dual-source docs (llms.txt + full) + Levenshtein fuzzy matching + pinned duckdb-swift + native error messages |

## v2.0.0 重點

- **TF-IDF 搜尋引擎**：倒排索引 + cosine similarity，比 substring match 精準一個數量級
- **雙來源文檔**：llms.txt (3KB 精簡版) + duckdb-docs.md (5MB 完整版)，llms.txt 命中加 1.5× 分數
- **Levenshtein fuzzy matching**：`read_csvs` → `read_csv`、`JSON_EXTRACT` → `json_extract`
- **ETag/Last-Modified 條件式快取**：不再每 24h 重下 5MB
- **Pinned duckdb-swift**：避免 storage format 相容性炸彈
- **DuckDB 原生錯誤訊息**：`Binder Error` / `Catalog Error` / `Parser Error` 直接穿透到 MCP response，不再是 opaque `error N`（[fix #1](https://github.com/PsychQuant/che-duckdb-mcp/issues/1)）

## 輸出格式

`db_query` 支援三種輸出格式：

- **json**: 結構化 JSON（預設）。看起來像數字的文字會變成數字、很大的數字會捨入、`NULL` 的欄位會漏掉，`inf` 與 `nan` 會讓 server 結束（[#11](https://github.com/PsychQuant/che-duckdb-mcp/issues/11)）
- **markdown**: 表格格式（適合閱讀）
- **csv**: CSV 格式。值要精確時用這個；`NULL` 與空字串看起來一樣

`HUGEINT`（整數的 `sum()`）、清單、struct、`TIMESTAMPTZ` 等型別的值目前不會出現在結果裡（[#4](https://github.com/PsychQuant/che-duckdb-mcp/issues/4)），先轉成 `VARCHAR`。結果被 `limit` 截斷時，只有 markdown 會說明（[#19](https://github.com/PsychQuant/che-duckdb-mcp/issues/19)）。

## 技術細節

- **語言**: Swift 5.9+
- **平台**: macOS 13.0+
- **MCP SDK**: swift-sdk 0.12.0
- **DuckDB**: duckdb-swift pinned revision `4d9fb7c`（DuckDB v1.6.0-dev3343）
- **快取**: `~/.cache/che-duckdb-mcp/`（HTTP 條件式更新）

## 安全考量

1. `db_query` 與 `db_describe` 只讀：一次只執行一個敘述，由 DuckDB 的 parser 確認它是查詢，在唯讀交易裡執行（`db_execute` 開的交易還沒結束時，在那個交易裡執行），有副作用的函式會被拒絕
2. 預設限制返回 1000 行
3. 支援唯讀模式（`db_connect` 的 `read_only: true`），檔案要已經存在
4. **沒有記憶體上限**（[#7](https://github.com/PsychQuant/che-duckdb-mcp/issues/7)）：中間結果很大的查詢可能用光整台電腦的記憶體
5. **Local-use only**：錯誤訊息含檔案路徑、schema、SQL 片段，不適合未經 sanitize 的遠端部署

## 連結

- **原始碼**: https://github.com/PsychQuant/che-duckdb-mcp
- **Releases**: https://github.com/PsychQuant/che-duckdb-mcp/releases
- **Issues**: https://github.com/PsychQuant/che-duckdb-mcp/issues
