# Che's Claude Code Plugins

個人 Claude Code Plugin Marketplace，專注於學術研究與生產力工具。

**要找 plugin 時，先看 [所有 marketplace 的總目錄](MARKETPLACES.md)**：它列出這裡與其他公開 marketplace 目前收錄的每一個 plugin，以及安裝時要用的名稱。

> ## 📦 IDD has moved
>
> **`issue-driven-dev` 從本 marketplace 搬到 [`PsychQuant/issue-driven-development`](https://github.com/PsychQuant/issue-driven-development) 自立門戶（自 2026-05-02）。**
>
> 既有 install 需重新指 source：
>
> ```bash
> claude plugin uninstall issue-driven-dev@psychquant-claude-plugins
> claude plugin marketplace add PsychQuant/issue-driven-development
> claude plugin install issue-driven-dev@issue-driven-development
> ```
>
> 設定（`.claude/issue-driven-dev.local.json`、`.claude/.idd/`）在 project repo 裡，不用搬。

> ## 🎨 創作類 plugin has moved
>
> **`che-pixel-mcp` / `che-svg-mcp` / `che-creative-suite` 從本 marketplace 搬到 [`PsychQuant/macreate`](https://github.com/PsychQuant/macreate)（原生 macOS 創作/媒體 marketplace，macdoc 的創作側雙生子；自 2026-07-19）。**
>
> 既有 install 需重新指 source，例如：
>
> ```bash
> claude plugin uninstall che-pixel-mcp@psychquant-claude-plugins
> claude plugin marketplace add PsychQuant/macreate
> claude plugin install che-pixel-mcp@macreate   # 或 che-svg-mcp / che-creative-suite
> ```

## 安裝

```bash
# 添加 Marketplace
/plugin marketplace add PsychQuant/psychquant-claude-plugins

# 安裝 Plugin
/plugin install che-things-mcp@psychquant-claude-plugins
/plugin install che-duckdb-mcp@psychquant-claude-plugins
```

## 遷移公告（2026-07）

`che-word-mcp` 與 `macdoc` 兩個 plugins 已遷移至 [PsychQuant/macdoc marketplace](https://github.com/PsychQuant/macdoc)（PsychQuant/macdoc#112）。既有安裝者請重新指向新 marketplace：

```bash
claude plugin uninstall che-word-mcp@psychquant-claude-plugins   # 或 macdoc@psychquant-claude-plugins
claude plugin marketplace add PsychQuant/macdoc
claude plugin install che-word-mcp@macdoc                        # 或 macdoc@macdoc
```

新 marketplace 另提供 `che-pdf-mcp`、`che-pptx-mcp`（首發），wrapper 含強化的供應鏈驗證（強制 sha256 + Developer ID 簽章鏈 + exec-time 重驗）。

## 收錄準則（#131 裁決，2026-08-14）

Plugin 的 source 放哪，依「有無獨立 source repo」分流：

| 形態 | 準則 |
|------|------|
| **有獨立 source repo 的 binary-wrapper plugin**（che-*-mcp 家族等） | **新增者預設「repo 即 plugin」**：shell（plugin.json／.mcp.json／wrapper／skills）住 source repo 的 `plugin/` 子樹，本 marketplace entry 以 **git-subdir source** 引用（先例：akashic-mcp，PsychQuant/Akashic-Library#275）。release 單 repo 化——shell bump 與 binary release 同 commit，不再跨 repo 同步 |
| **既有 11 個 binary-wrapper plugin** | **不整批遷**——各自於下次 release 時機會主義遷移（該次本來就要動 shell，順勢搬遷邊際成本最低）；遷移程序複用 akashic 案（已知陷阱：`binary_version` validate warning、squash-merge × stacked-PR，見 Akashic-Library#275 verify） |
| **marketplace-native plugin**（純 skill／rules，無外部 repo） | 留在本 repo `plugins/`——沒有兩源問題，遷移無收益 |
| **完全自治**（連 entry 都自持） | 自架 marketplace（先例：che-word-mcp／macdoc、che-apple-mail-mcp）——適用於 plugin 家族自成生態者；與 git-subdir 的取捨：自架＝安裝入口也自管，git-subdir＝仍列本 marketplace |

## Plugins

這裡只挑幾個說明。完整的清單在 [總目錄](MARKETPLACES.md)。

| Plugin | 說明 | MCP Tools |
|--------|------|-----------|
| **che-things-mcp** | Things 3 任務管理 | 47 |
| **che-duckdb-mcp** | DuckDB 資料庫操作 | 14 |
| **r-shiny-debugger** | R Shiny App 功能測試 | - |
| **postgresql-guide** | PostgreSQL 文檔查詢助手 | - |
| **che-dropbox-ignore** | 列出開發工具在 Dropbox 資料夾裡產生的東西，只對使用者同意的停止同步（雲端與其他裝置上的會被刪掉） | - |
| **account-switch** | Claude Code 多帳號切換（原名 `claude-switch`） | - |
| **che-bot-toolkit** | Bot 開發工具集 | - |
| **che-xcode-mcp** | Xcode / App Store Connect | 80+ |

---

## MCP Server Plugins

### che-things-mcp

Things 3 任務管理，提供完整的 GTD 工作流程支援。

**需求**: [CheThingsMCP](https://github.com/kiki830621/che-things-mcp/releases) binary

```bash
# 快速指令
/today                    # 今日任務
/inbox                    # 收件匣
/quick-task Buy milk      # 快速建立任務
/projects                 # 專案總覽
/upcoming                 # 即將到來
```

| 功能分類 | 說明 |
|----------|------|
| List Access | Inbox, Today, Upcoming, Anytime, Someday, Logbook |
| Task CRUD | 建立、更新、完成、刪除、搜尋任務 |
| Project/Area | 專案與區域管理 |
| Tags | 標籤管理（支援階層） |
| Batch Ops | 批次建立、完成、刪除、移動、更新 |
| Checklist | 子項目清單管理 |

---

### che-ical-mcp → 已遷出

`che-ical-mcp`（macOS 行事曆 & 提醒事項）於 2026-07-07 自本 marketplace 移除，
改由 source repo **[che-ical-mcp](https://github.com/PsychQuant/che-ical-mcp)**
自己的 marketplace 發布，plugin 與其 Swift binary source 同 repo：

```bash
/plugin marketplace add PsychQuant/che-ical-mcp
/plugin install che-ical-mcp@che-ical-mcp
```

目前版本與其他安裝方式請見該 repo 的 README。

---

### che-apple-mail-mcp → 已遷出

`che-apple-mail-mcp` 於 2026-08-05 遷至自營 marketplace
**[che-apple-mail-mcp](https://github.com/PsychQuant/che-apple-mail-mcp)**，
與其 Swift binary source 同 repo（比照 `che-ical-mcp` 的 co-locate 形式）：

```bash
/plugin marketplace add PsychQuant/che-apple-mail-mcp
/plugin install che-apple-mail-mcp@che-apple-mail-mcp
```

呼叫方式不變：`/che-apple-mail-mcp:archive-mail` 等 command 與 skill 名皆相同。

---

## Skill Plugins

### plugin / MCP / CLI 開發工具 → 已遷出

`plugin-tools`、`mcp-tools`、`cli-tools`、`doc-tools` 於 2026-07-30 遷至獨立
marketplace **[che-plugin-devtools](https://github.com/PsychQuantAgent/che-plugin-devtools)**，
並整併為兩個 plugin：

```bash
/plugin marketplace add PsychQuantAgent/che-plugin-devtools
/plugin install devtools@che-plugin-devtools       # plugin + MCP + CLI 發布管道（24 skills）
/plugin install doc-guardian@che-plugin-devtools   # 文件紀律守門（4 skills + 3 hooks）
```

呼叫方式：`/devtools:mcp-deploy`、`/devtools:plugin-update`、`/doc-guardian:changelog-validate`。
skill 名不變，只有 plugin 前綴改變。

遷出理由與完整設計見
[遷移設計文件](docs/superpowers/specs/2026-07-30-che-plugin-devtools-migration-design.md)。

| Command | 用途 |
|---------|------|
| `diagnose` | 確認 MCP Server 連線正常 |
| `debug` | 診斷功能問題（權限、框架特定） |
| `test` | 驗證所有 tools 正常運作 |
| `new-mcp-app` | 互動式建立新 MCP 專案 |
| `mcp-deploy` | 編譯、打包、發布 GitHub Release |
| `mcp-upgrade` | 分析專案並提供升級建議 |
| `mcp-install` | 從 GitHub Release 下載安裝 |
| `mcpb-sync` | Binary 一致性同步（Swift） |

---

### r-shiny-debugger

整合前端 (agent-browser) 與後端 (R console) 的 R Shiny App 功能測試。

```bash
/shiny-debug
/shiny-debug 上傳 CSV 後圖表會更新
```

---

### ai-docs-guide → 已退役

`ai-docs-guide` 於 2026-07-29（v1.5.0）退役，自本 marketplace 移除，由
[livedocs](https://github.com/PsychQuantAgent/livedocs) 的 `look-up` skill 取代。livedocs 現在由
`claude-code-logos` marketplace 發布（原本的 `livedocs-marketplace` 已於 2026-11 移除），
安裝方式見該 repo 的 README。原始碼保留在
[`archive/ai-docs-guide/`](archive/ai-docs-guide/)，退役說明見其
[CHANGELOG](archive/ai-docs-guide/CHANGELOG.md)。

### che-biblatex-mcp → 已退役

`che-biblatex-mcp` 於 2026-12-27 退役，由 [macdoc](https://github.com/PsychQuant/macdoc) 的
`macdoc bib validate`、`fix`、`diff-zotero` 取代（CLI 0.18.0+，PsychQuant/macdoc#379）。
它很少被呼叫，卻在每個 session 都開著一個 server。查詢、新增、修改、刪除與純文字匯入沒有對應的子命令：
直接編輯 `.bib` 檔，再用 `validate` 檢查。既有安裝者依序執行：
`claude plugin uninstall che-biblatex-mcp@psychquant-claude-plugins`、`claude plugin marketplace add PsychQuant/macdoc`、
`claude plugin install macdoc@macdoc`。原始碼保留在 [`archive/che-biblatex-mcp/`](archive/che-biblatex-mcp/)。

## Moved plugins

| Plugin | New home |
|--------|----------|
| `perspective-writer` | Standalone marketplace [PsychQuant/perspective-writer](https://github.com/PsychQuant/perspective-writer)（2026-07-18 抽出，#116）。安裝：`claude plugin marketplace add PsychQuant/perspective-writer` + `claude plugin install perspective-writer@perspective-writer` |
| `che-latex-mcp` | [PsychQuant/macdoc marketplace](https://github.com/PsychQuant/macdoc)（2026-12 移出，PsychQuant/macdoc#258）。既有安裝者依序執行：`claude plugin uninstall che-latex-mcp@psychquant-claude-plugins`、`claude plugin install che-latex-mcp@macdoc`。還沒加過這個 marketplace 時，先執行 `claude plugin marketplace add PsychQuant/macdoc` |

## License

MIT
