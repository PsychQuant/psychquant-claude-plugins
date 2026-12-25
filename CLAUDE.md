# CLAUDE.md

This file provides guidance to Claude Code when working with this plugin marketplace.

## 專案概覽

這是 Che Cheng 的個人 Claude Code Plugin Marketplace，專注於學術研究與生產力工具。

## 目錄結構

```
psychquant-claude-plugins/
├── .claude-plugin/
│   └── marketplace.json         # Marketplace 索引（版本必須與 plugin.json 同步）
├── docs/
│   ├── plugin-file-schemas.md   # 所有設定檔的正確格式規範
│   └── marketplaces.json        # 總目錄收錄哪些存放庫
├── plugins/                     # 每個 plugin 一個目錄；目前收錄哪些以 marketplace.json 為準
├── MARKETPLACES.md              # 所有公開 marketplace 的總目錄（由程式產生，不要手動修改）
├── .github/
│   ├── actions/check-marketplace/  # 各 marketplace 共用的檢查
│   └── workflows/
└── README.md
```

## Plugins 說明

### r-shiny-debugger (v1.0.0)

**用途**: 功能測試導向的 R Shiny App Debug 工具

**依賴**:
- `agent-browser` CLI 工具（全域安裝）
- R 和 Rscript

**使用**:
```bash
/shiny-debug                           # 互動模式
/shiny-debug 上傳 CSV 後圖表會更新      # 口頭描述測試
/shiny-debug --file                    # 執行 .shiny-tests.yaml
/shiny-debug --file test_upload        # 執行指定測試案例
```

**功能**:
- 自動啟動 Shiny app 並監控 R console
- 使用 agent-browser 進行前端互動
- 支援口頭描述的功能測試
- 支援 `.shiny-tests.yaml` 定義測試案例
- 同時觀察前端 UI 變化和後端 R 輸出

### che-dropbox-ignore (v3.0.0)

**用途**: 列出開發工具在 Dropbox 資料夾裡產生的東西，只對使用者同意的路徑設定標記，讓 Dropbox 停止同步，並刪掉雲端與其他裝置上的那一份

**背景**:
- Dropbox 的說明寫，標記之後本機的那一份留著，雲端與其他裝置上的會刪掉。所以沒有 hook，也不會自己標記（#264）
- `~/Library/CloudStorage` 底下（File Provider）用 `com.apple.fileprovider.ignore#P`，其他用 `com.dropbox.ignored`。這是照 Dropbox 的說明，沒有在真的 Dropbox 裡試過

**使用**: `/dropbox-ignore [資料夾]`：先列出，使用者同意之後才標記

**開發**: 改了 `Sources/main.swift` 要執行 `plugins/che-dropbox-ignore/build.sh`，把編譯好的 `bin/dropbox-ignore` 一起提交。測試只用暫時的家目錄：`python3 tests/che-dropbox-ignore/test_dropbox_ignore.py`

---

## MCP 依賴說明

### apple-mail MCP

**全域設定位置**: `~/.claude/settings.json`

**設定格式**:
```json
{
  "mcpServers": {
    "apple-mail": {
      "command": "path/to/apple-mail-mcp"
    }
  }
}
```

**工具命名規則**:
- MCP 工具前綴格式：`mcp__{server-key}__`
- 範例：`mcp__apple-mail__search_emails`

**在 plugin 中聲明依賴**:
```yaml
---
allowed-tools: mcp__apple-mail__*, Bash(mkdir:*), Read, Write, Glob
---
```

## 開發指南

### ⚠️ 檔案格式規範

**寫入或修改 hooks.json、plugin.json、marketplace.json、.mcp.json、SKILL.md 前，必須先查閱 [`docs/plugin-file-schemas.md`](docs/plugin-file-schemas.md)。**

歷史上最常見的錯誤是 hooks.json 格式不對（少了 `hooks` 陣列包裝層），導致 plugin failed to load。

### 新增 / 更新 Plugin

1. 在 `plugins/` 下建立目錄
2. 建立 `.claude-plugin/plugin.json`
3. 建立 `skills/` 目錄（推薦）或 `commands/` 目錄
4. **必須** 同步更新 `.claude-plugin/marketplace.json`（版本號 + 描述 + 新 entry）
5. **必須** bump 版本號（否則 `claude plugin update` 不會更新 cache）
6. 新增、改名或移除 plugin 時，執行 `python3 scripts/build_marketplace_directory.py` 更新總目錄。改名或移除時，還要在 `marketplace.json` 的 `renames` 加一行，否則已經安裝的人只會看到「找不到 plugin」

> **重要**：每次修改任何 plugin 時，**都必須同步更新 `.claude-plugin/marketplace.json`** 中對應的 entry。marketplace.json 是 Marketplace 的索引，不同步會導致 `claude plugin update` 說 "already at latest" 而跳過更新。

### Plugin 結構範本

```
plugins/new-plugin/
├── .claude-plugin/
│   └── plugin.json           # Manifest（唯一在此目錄的檔案）
├── skills/                   # 推薦：使用 skills 而非 commands
│   └── skill-name/
│       └── SKILL.md
├── hooks/                    # 可選
│   └── hooks.json
├── .mcp.json                 # 可選：MCP server 定義
└── README.md                 # 建議
```

> **注意**：skills/、hooks/、agents/ 必須在 plugin root，**不在** `.claude-plugin/` 裡面。

### Skills vs Commands

官方文件明確指出 "Custom commands have been merged into skills"。**新建功能一律用 skills**。

| | Commands (舊) | Skills (新) |
|---|---|---|
| 路徑 | `commands/foo.md` | `skills/foo/SKILL.md` |
| 附帶檔案 | 不支援 | 支援整個目錄 |
| Claude 自動觸發 | 不行 | 可以（靠 description） |
| 分叉上下文 | 不行 | `context: fork` |

### 更新流程

修改 plugin 後的完整同步流程（或直接用 `/devtools:plugin-update`）：

```bash
# 1. bump 版本（plugin.json + marketplace.json）
# 2. commit + push
git add ... && git commit -m "..." && git push

# 3. 同步 marketplace cache
claude plugin marketplace update psychquant-claude-plugins

# 4. 更新已安裝的 plugin（需要 @marketplace 後綴）
claude plugin update {name}@psychquant-claude-plugins

# 5. 重啟 Claude Code
```

### GitHub Actions 的檢查

`.github/actions/check-marketplace` 檢查一個 marketplace 裡的每個 plugin 都裝得起來。用法與會擋下哪些問題見 [它的 README](.github/actions/check-marketplace/README.md)。在本機執行：

```bash
python3 .github/actions/check-marketplace/check_marketplace.py . --base "$(git merge-base origin/main HEAD)"
```

## 安裝方式

```bash
# 添加 Marketplace
/plugin marketplace add PsychQuant/psychquant-claude-plugins

# 安裝 Plugin
/plugin install r-shiny-debugger@psychquant-claude-plugins
```

---

最後更新: 2026-03-14
維護者: Che Cheng
