# 所有 marketplace 的總目錄

87 個 plugin，分在 36 個公開的 marketplace。先加 marketplace，再安裝 plugin，例如：

```bash
claude plugin marketplace add PsychQuant/macdoc
claude plugin install che-word-mcp@macdoc
```

`@` 後面是 marketplace 的名稱，不一定和存放庫同名，所以下表直接寫出安裝時要用的全名。

> 這一頁由 `python3 scripts/build_marketplace_directory.py` 產生，請不要手動修改。
> 增減 marketplace 時改 [`docs/marketplaces.json`](docs/marketplaces.json)，再重新執行。

## 開發流程與 AI 協作

| 安裝時的名稱 | 用途 | marketplace |
|---|---|---|
| `issue-driven-dev@issue-driven-development` | 以 GitHub issue 為中心的開發流程：開 issue、診斷、實作、驗證、結案 | [PsychQuant/issue-driven-development](https://github.com/PsychQuant/issue-driven-development) |
| `idd-route@issue-driven-development` | 依過去的驗證紀錄，建議一張 issue 適合交給哪個模型 | [PsychQuant/issue-driven-development](https://github.com/PsychQuant/issue-driven-development) |
| `parallel-ai-agents@parallel-ai-agents` | 多個 AI 從不同角度同時審閱程式碼、論文、講義或會議記錄，再合併結果 | [PsychQuant/parallel-ai-agents](https://github.com/PsychQuant/parallel-ai-agents) |
| `pai-lenses@parallel-ai-agents` | parallel-ai-agents 的 lens pack（層 ②）：以 CSV 提供可疊加的 reviewer lens | [PsychQuant/parallel-ai-agents](https://github.com/PsychQuant/parallel-ai-agents) |
| `codex-pro@codex-pro` | 在 Claude Code 裡使用 Codex：審查、挑戰設計、交付難題、批次處理與圖片核對 | [PsychQuant/codex-pro](https://github.com/PsychQuant/codex-pro) |
| `axiom-driven-dev@axiom-driven-development` | 以公理系統描述一個存放庫的開發方法。目前只有骨架，還沒有 skill | [axiom-driven-development/axiom-driven-development](https://github.com/axiom-driven-development/axiom-driven-development) |
| `che-axiom-systems@che-axiom-systems` | 捕捉、建立、驗證跨領域公理化系統，並以 axiom-based 自動把公理帶進對話 | [axiom-driven-development/che-axiom-systems](https://github.com/axiom-driven-development/che-axiom-systems) |
| `optimal-browser@optimal-browser` | Checks the risk of a site before opening it and picks the browser | [OptimalBrowser/optimal-browser](https://github.com/OptimalBrowser/optimal-browser) |
| `agent-browser@optimal-browser` | Headless Chrome automation CLI for AI agents, by Vercel Labs | [OptimalBrowser/optimal-browser](https://github.com/OptimalBrowser/optimal-browser) |
| `safari-browser@optimal-browser` | Automates your own Safari on macOS | [OptimalBrowser/optimal-browser](https://github.com/OptimalBrowser/optimal-browser) |

## Claude Code 與 plugin 工具

| 安裝時的名稱 | 用途 | marketplace |
|---|---|---|
| `harness-devtools@che-plugin-devtools` | 提供 29 個 Claude Code 技能，涵蓋外掛、MCP、Swift CLI 和 iOS／macOS App 的開發與發布 | [PsychQuantAgent/che-plugin-devtools](https://github.com/PsychQuantAgent/che-plugin-devtools) |
| `doc-guardian@che-plugin-devtools` | 文件紀律守門 —— 確保 CHANGELOG / README / CLAUDE.md / wiki 不落後於 code | [PsychQuantAgent/che-plugin-devtools](https://github.com/PsychQuantAgent/che-plugin-devtools) |
| `skill-best-practices@claude-code-logos` | Evidence-based practices for writing better Claude Code skills — 9 practices from… | [PsychQuantAgent/claude-code-logos](https://github.com/PsychQuantAgent/claude-code-logos) |
| `live-checks@claude-code-logos` | The shared format of a project's live-check CSV — one row per run against the real thing… | [PsychQuantAgent/claude-code-logos](https://github.com/PsychQuantAgent/claude-code-logos) |
| `access-routes@claude-code-logos` | A shared way to describe the routes a project can take to an outside system (its files… | [PsychQuantAgent/claude-code-logos](https://github.com/PsychQuantAgent/claude-code-logos) |
| `livedocs@claude-code-logos` | Answer questions about a library, SDK or CLI from its primary source, read live… | [PsychQuantAgent/claude-code-logos](https://github.com/PsychQuantAgent/claude-code-logos) |
| `archive-first@claude-code-logos` | Hooks that refuse a Bash rm, rmdir or unlink whose command text names a path under… | [PsychQuantAgent/claude-code-logos](https://github.com/PsychQuantAgent/claude-code-logos) |
| `progress-bar@cc-mods` | 背景跑的指令(pytest、安裝、下載)在提示列上方顯示進度條:讀輸出裡的百分比,兩次讀數之間依估計的速率往前走、顯示還要多久 | [PsychQuantAgent/cc-mods](https://github.com/PsychQuantAgent/cc-mods) |
| `ltm@claude-code-ltm` | 查詢這台機器上過去的 Claude Code 對話 | [PsychQuantAgent/claude-code-ltm](https://github.com/PsychQuantAgent/claude-code-ltm) |
| `claude-hot-limit@claude-hot-limit` | 致敬「最燙的 bucket」— PreToolUse hook（pacing-guard）守住 Workflow/Agent fan-out 的啟動節奏：滾動窗口內啟動數超上限就… | [PsychQuantAgent/claude-hot-limit](https://github.com/PsychQuantAgent/claude-hot-limit) |
| `cswap-connector@cswap-connector` | Shows claude-swap (cswap) account usage to Claude at session start and proposes account… | [PsychQuantAgent/cswap-connector](https://github.com/PsychQuantAgent/cswap-connector) |
| `model-effort-claude@llm-selection` | Choose the Claude model and effort level for each situation: session, subagents, Workflow… | [PsychQuantAgent/llm-selection](https://github.com/PsychQuantAgent/llm-selection) |

## 文件與文獻

| 安裝時的名稱 | 用途 | marketplace |
|---|---|---|
| `che-word-mcp@macdoc` | Word (.docx) MCP server — Swift-native OOXML 讀寫，248 tools（段落/表格/樣式/註腳/追蹤修訂/方程式/內容控制/欄位/腳本管… | [PsychQuant/macdoc](https://github.com/PsychQuant/macdoc) |
| `macdoc@macdoc` | macOS 原生文件處理 CLI — 格式轉換、VLM OCR（含 host profile 設定）、SRT 處理 | [PsychQuant/macdoc](https://github.com/PsychQuant/macdoc) |
| `che-pdf-mcp@macdoc` | PDF 文件處理 MCP server — PDFKit 解析與文字提取、Vision OCR（原生 macOS）、圖片/區域擷取、亂碼區域偵測 | [PsychQuant/macdoc](https://github.com/PsychQuant/macdoc) |
| `che-pptx-mcp@macdoc` | PowerPoint (.pptx) MCP server — PresentationML 解析與生成：slides、shapes、tables、notes、theme、mark… | [PsychQuant/macdoc](https://github.com/PsychQuant/macdoc) |
| `docflow@macdoc` | Git-flow analog for documents — semantic synthesis, multi-version comparison… | [PsychQuant/macdoc](https://github.com/PsychQuant/macdoc) |
| `che-latex-mcp@macdoc` | 讓 AI 完全清楚 LaTeX 修正的結果 — 改一行 source 立刻知道 PDF 第幾頁變了、變成什麼樣、有沒有副作用、有沒有新 bug、PDF review 紅圈對到哪個… | [PsychQuant/macdoc](https://github.com/PsychQuant/macdoc) |
| `akashic-mcp@akashic` | Akashic-Library MCP server — file-based canonical literature store: search, relations… | [PsychQuant/Akashic-Library](https://github.com/PsychQuant/Akashic-Library) |
| `akashic-discovery@akashic` | Akashic-Library 文獻探索 skills（引用追溯、被引、關聯、作者與期刊著作）——依賴 akashic-mcp 的 canonical store | [PsychQuant/Akashic-Library](https://github.com/PsychQuant/Akashic-Library) |
| `truth-conditions@truth-conditions` | 文件對來源素材的忠實度查核 | [PsychQuant/truth-conditions](https://github.com/PsychQuant/truth-conditions) |

## 學術研究與寫作

| 安裝時的名稱 | 用途 | marketplace |
|---|---|---|
| `research-submission@research-workflow` | 投稿須知的一手來源語料庫（原名 live-submission-guidelines）：期刊與研討會 | [Academic-Toolkit/research-workflow](https://github.com/Academic-Toolkit/research-workflow) |
| `research-meetings@research-workflow` | 研究會議紀錄：研究討論、統計諮詢、合作會面的錄音或逐字稿 → 可溯源的研究會議紀錄（標楷體 .tex → PDF），每一點指得回逐字稿 | [Academic-Toolkit/research-workflow](https://github.com/Academic-Toolkit/research-workflow) |
| `research-design@research-workflow` | 研究設計階段的文件：研究假設說明（研究假設一覽） | [Academic-Toolkit/research-workflow](https://github.com/Academic-Toolkit/research-workflow) |
| `research-presentation@research-workflow` | 研究發表階段的文件：海報或短講的備忘稿 | [Academic-Toolkit/research-workflow](https://github.com/Academic-Toolkit/research-workflow) |
| `research-analysis@research-workflow` | 資料分析階段：以一個 analysis（一個 R 專案）為單位的資料夾與五層資料規範、xlsx → 原樣 CSV 的 R 範本，以及用 marker 把文獻 PDF／DOCX… | [Academic-Toolkit/research-workflow](https://github.com/Academic-Toolkit/research-workflow) |
| `research-grants@research-workflow` | 研究計畫的申請書與報告：照補助單位的範本或表格寫並逐條核對 | [Academic-Toolkit/research-workflow](https://github.com/Academic-Toolkit/research-workflow) |
| `academic-slides@academic-slides` | Design, scaffold, and check academic slide decks (Quarto revealjs with a mirrored beamer… | [Academic-Toolkit/academic-slides](https://github.com/Academic-Toolkit/academic-slides) |
| `perspective-writer@perspective-writer` | Write letters, emails, autobiographies, and formal documents by simulating the writer's… | [Academic-Toolkit/perspective-writer](https://github.com/Academic-Toolkit/perspective-writer) |
| `propositions@manuscript-tools` | Author-claim ledger infrastructure: JSONL propositions, R1-R13 validator, audit chain… | [ManuscriptTools/manuscript-tools](https://github.com/ManuscriptTools/manuscript-tools) |
| `tschema-check@manuscript-tools` | Source-fidelity review for documents written from source material: three-layer method… | [ManuscriptTools/manuscript-tools](https://github.com/ManuscriptTools/manuscript-tools) |
| `flow@manuscript-tools` | Plan an article as a flow, before its sentences or from a draft: lay out the flow, make… | [ManuscriptTools/manuscript-tools](https://github.com/ManuscriptTools/manuscript-tools) |
| `cite-check@manuscript-tools` | Check the citations of a LaTeX manuscript against the cited works themselves: entries… | [ManuscriptTools/manuscript-tools](https://github.com/ManuscriptTools/manuscript-tools) |
| `che-ntucool@che-ntucool` | NTU COOL (Canvas LMS) — che-ntucool CLI (state, modules, quizzes from markdown… | [PsychQuant/che-ntucool-mcp](https://github.com/PsychQuant/che-ntucool-mcp) |

## 語音、影像與創作

| 安裝時的名稱 | 用途 | marketplace |
|---|---|---|
| `che-pixel-mcp@macreate` | Pixel MCP Server — Swift 原生 Core Image 操作，36 個工具，200+ 濾鏡，Session-based 點陣圖形編輯 | [PsychQuant/macreate](https://github.com/PsychQuant/macreate) |
| `che-svg-mcp@macreate` | SVG MCP Server — Swift 原生 XML 操作，33 個工具，Session-based 向量圖形編輯 | [PsychQuant/macreate](https://github.com/PsychQuant/macreate) |
| `che-creative-suite@macreate` | Creative Suite — 協調 che-svg-mcp（向量）與 che-pixel-mcp（點陣）的圖形處理工作流，含 creative-router skill 與… | [PsychQuant/macreate](https://github.com/PsychQuant/macreate) |
| `bestasr@bestasr` | bestASR for agents: bundles the bestasr-mcp MCP server (benchmark-driven ASR routing over… | [bestLocalAI/bestASR](https://github.com/bestLocalAI/bestASR) |
| `bestocr@bestocr` | bestOCR for agents: bundles the bestocr-mcp MCP server (evidence-based multi-engine OCR… | [bestLocalAI/bestOCR](https://github.com/bestLocalAI/bestOCR) |
| `plaud-mcp-connector@plaud-mcp-connector` | Bundles the official Plaud MCP, then adds what it cannot do: full-text search across… | [PsychQuant/plaud-mcp-connector](https://github.com/PsychQuant/plaud-mcp-connector) |
| `mic-frequency-response@psychquant-music` | Build a queryable microphone response database from manufacturer numeric values or… | [Vibe-Music-Production/mic-frequency-response](https://github.com/Vibe-Music-Production/mic-frequency-response) |

## Mac 與日常 app

| 安裝時的名稱 | 用途 | marketplace |
|---|---|---|
| `che-apple-notes-mcp@psychquant-claude-plugins` | Apple Notes MCP server — 21 tools | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `r-shiny-debugger@psychquant-claude-plugins` | 功能測試導向的 R Shiny App Debug 工具，整合 agent-browser（前端）與 R console（後端）+ shiny-adaptive-walk… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-things-mcp@psychquant-claude-plugins` | Things 3 任務管理 MCP Server - 47 個工具支援完整 GTD 工作流程 | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-duckdb-mcp@psychquant-claude-plugins` | Swift-native DuckDB MCP + guidance Skill — dual-source docs (llms.txt + full) with TF-IDF… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `postgresql-guide@psychquant-claude-plugins` | Auto-triggered Skill for querying PostgreSQL official documentation | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `account-switch@psychquant-claude-plugins` | Claude Code 多帳號管理：切換帳號、列出帳號、自動設定 IDE symlink 解決 VS Code 偵測問題 | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-xcode-mcp@psychquant-claude-plugins` | App Store Connect MCP Server — 99 tools across 15 domain managers covering the full ASC… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-dropbox-ignore@psychquant-claude-plugins` | Dropbox 同步排除管理 — 自動對 .git、build artifacts 等設定 com.dropbox.ignored xattr | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-bot-toolkit@psychquant-claude-plugins` | Bot 開發工具集 | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `archive-first@psychquant-claude-plugins` | 阻止 AI 刪除 archive/ 與 archived/ 底下的檔案 | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-zotero-mcp@psychquant-claude-plugins` | Zotero reference manager + academic search + knowledge graph MCP Server | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `r-docs-guide@psychquant-claude-plugins` | Auto-triggered Skills for querying R package documentation via WebFetch | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-apple-dev@psychquant-claude-plugins` | Apple platform development toolkit — build, deploy, debug, device management for Xcode… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `tool-finder@psychquant-claude-plugins` | 找出任務可用的工具（MCP、Skills、CLI）或搜尋更好的替代方案 | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `safari-browser@psychquant-claude-plugins` | macOS native browser automation via Safari + AppleScript — permanent login, upload… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `gifthub@psychquant-claude-plugins` | GiftHub CLI integration — auto-detect GiftHub config (v2 .claude/.gfs/config.json or v1… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `batch-ocr@psychquant-claude-plugins` | Folder-level OCR pipeline orchestrator wrapping macdoc — PDF→PNG split, parallel OCR with… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `agent-cacher@psychquant-claude-plugins` | Explicit-lookup cache for AI agent shell calls — records every invocation to SQLite… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `bestocr@psychquant-claude-plugins` | Text-recognition routing for documents — probe first (born-digital → text-layer… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-biblatex-mcp@psychquant-claude-plugins` | BibLaTeX MCP server — parse, validate (APA 7), auto-fix, section classify, and diff… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `mcp-tcc@psychquant-claude-plugins` | MCP 開發時的 macOS TCC 授權：診斷 Apple Events／EventKit 授權卡住，並把 Info.plist、entitlements… | [PsychQuant/psychquant-claude-plugins](https://github.com/PsychQuant/psychquant-claude-plugins) |
| `che-apple-mail-mcp@che-apple-mail-mcp` | Apple Mail tools and Markdown archiving workflows for macOS | [PsychQuant/che-apple-mail-mcp](https://github.com/PsychQuant/che-apple-mail-mcp) |
| `che-ical-mcp@che-ical-mcp` | macOS 行事曆與提醒事項 MCP Server - EventKit 整合，29 個工具，--cli 直接呼叫模式、--setup TCC 預授權（前景… | [PsychQuant/che-ical-mcp](https://github.com/PsychQuant/che-ical-mcp) |
| `che-telegram-mcp@che-msg` | Telegram MCP Server Plugin — Bot API + 個人帳號 TDLib 全功能存取（telegram-all 32 個工具、telegram-bot… | [PsychQuant/che-msg](https://github.com/PsychQuant/che-msg) |
| `che-slack-mcp@che-msg` | Slack MCP Server Plugin — 以本人身分（瀏覽器 session token）連上你登入的每個 Slack workspace：讀、搜尋、送訊息、把… | [PsychQuant/che-msg](https://github.com/PsychQuant/che-msg) |
| `che-line-mcp@che-msg` | LINE macOS 背景擷取與五項本機查詢 | [PsychQuant/che-msg](https://github.com/PsychQuant/che-msg) |
| `che-archive-lines@che-msg` | 歸檔 LINE macOS 聊天記錄到文字檔，使用座標點擊自動化 | [PsychQuant/che-msg](https://github.com/PsychQuant/che-msg) |
| `che-keychain@che-keychain` | Native NSAlert credential prompt rendered inside a signed binary's own process. set… | [PsychQuant/che-keychain](https://github.com/PsychQuant/che-keychain) |
| `che-container-mcp@che-container-mcp` | Apple container MCP Server - 7 個工具跑 Linux 容器工作（含長時間 CI）：立即回傳 job id、狀態落盤跨重啟、exit code… | [PsychQuant/che-container-mcp](https://github.com/PsychQuant/che-container-mcp) |
| `omlx-connector@omlx-connector` | Delegate text work to a local model on oMLX — summarize, rewrite, and classify content… | [PsychQuant/omlx-connector](https://github.com/PsychQuant/omlx-connector) |
| `anything-downloader@anything-downloader` | 下載配方的一手語料庫 — 查得到就照配方抓、查不到就現場探測並收錄回去 | [PsychQuant/anything-downloader](https://github.com/PsychQuant/anything-downloader) |
| `rush@rush` | Wraps the PsychQuant/rush binary (binaryVersion-pinned auto-download). 27 tools: rail… | [PsychQuant/rush](https://github.com/PsychQuant/rush) |
| `mac-printer@mac-helpdesk` | Mac 印表機連線與預設設定：印不出來時找出印表機在網路的哪一層（同網段、上層路由器、只開著 Wi-Fi Direct）並把佇列改到連得到的位址 | [MacHelpdesk/mac-helpdesk](https://github.com/MacHelpdesk/mac-helpdesk) |
| `mac-dropbox@mac-helpdesk` | Dropbox 在 Mac 上卡住不同步時，量測 Dropbox 與 macOS File Provider 的狀態，對照一份已知問題的知識庫（problems.json）找出是哪… | [MacHelpdesk/mac-helpdesk](https://github.com/MacHelpdesk/mac-helpdesk) |
| `mac-timemachine-fix@mac-helpdesk` | 時光機備份一直失敗、好幾天沒有成功時，量測時光機的設定、本機參考快照、兩邊的剩餘空間與 backupd 的 log，對照一份已知問題的知識庫（problems.json）找出原因… | [MacHelpdesk/mac-helpdesk](https://github.com/MacHelpdesk/mac-helpdesk) |
| `mac-resource-diagnose@mac-helpdesk` | Mac 變慢、風扇一直轉、一登入就很卡時，量測 CPU 負載、記憶體壓力與 swap、最吃資源的程序，以及登入時會自動啟動的背景項目，對照一份已知問題的知識庫（problems.j… | [MacHelpdesk/mac-helpdesk](https://github.com/MacHelpdesk/mac-helpdesk) |
| `mac-icloud-offload@mac-helpdesk` | 把影音檔搬進 iCloud 雲碟，等 iCloud 回報上傳完成，再把它們改成僅線上，讓本機那一份不再佔空間 | [MacHelpdesk/mac-helpdesk](https://github.com/MacHelpdesk/mac-helpdesk) |
| `mac-remote-offload@mac-helpdesk` | 把影音檔經 SSH 搬到另一台 Mac 的磁碟（例如接在那台 Mac 上的外接碟）：複製過去，兩邊的 SHA-256 相同才寫進本機的搬移紀錄，紀錄裡有的檔案才會被刪除本機那一份… | [MacHelpdesk/mac-helpdesk](https://github.com/MacHelpdesk/mac-helpdesk) |
| `che-vpn@mac-helpdesk` | 在 macOS 用自然語言管理 Pulse VPN：列出、連線、中斷、新增與移除連線 | [MacHelpdesk/mac-helpdesk](https://github.com/MacHelpdesk/mac-helpdesk) |

## 出現在兩個以上 marketplace 的 plugin

名稱相同，只要安裝其中一個。兩邊的版本可能不同。

- `archive-first@claude-code-logos`、`archive-first@psychquant-claude-plugins`
- `bestocr@bestocr`、`bestocr@psychquant-claude-plugins`
- `safari-browser@optimal-browser`、`safari-browser@psychquant-claude-plugins`
