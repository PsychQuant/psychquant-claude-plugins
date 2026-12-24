---
name: batch-ocr
description: |
  Read every PDF of a folder with bestOCR on this Mac: one Markdown file per PDF, finished
  PDFs are skipped, failed ones are tried once more, and a log shows the progress. Trigger
  when user says "batch OCR", "OCR all the PDFs in this folder", "do OCR on 50+ PDFs",
  "transcript exam OCR", or invokes /batch-ocr.
argument-hint: "<directory-of-pdfs> [--engine auto] [--lang zh-Hant,en] [--math] [--document-class tabular] [--dpi 150]"
allowed-tools: Read, Grep, Glob, TaskCreate, TaskUpdate, TaskList
---

# batch-ocr — 辨識整個資料夾的 PDF

[bestOCR](https://github.com/bestLocalAI/bestOCR) 的 `bestocr` 一次辨識一份 PDF。`scripts/batch-ocr.sh` 把它用在整個資料夾上。

| 誰做 | 做什麼 |
|---|---|
| `bestocr` | 分頁、選引擎、引擎失敗時換下一個、寫出整份 PDF 的文字 |
| `batch-ocr.sh` | 逐份交給 `bestocr`、跳過已完成的、失敗的在最後重試一次、寫記錄 |

單一檔案直接用 `bestocr run <PDF>`,不需要這個 skill。

## 步驟

先建立這三項,完成一項就 `TaskUpdate → completed`:

```
TaskCreate(name="check",  description="確認資料夾,以及 PDF 需不需要 OCR;有數學式、多欄或表格時選好選項")
TaskCreate(name="read",   description="執行 scripts/batch-ocr.sh;結束碼 3 時把安裝方式給使用者看")
TaskCreate(name="report", description="回報完成、失敗、CHECK 的份數與用到的引擎;有失敗時指出 /batch-ocr-resume <PDF 資料夾>")
```

PDF 本來就有文字層時不需要 OCR。不確定時先跑 `bestocr triage <PDF>`。

執行的寫法見 `/batch-ocr`:資料夾寫成完整的路徑,用單引號包成一個參數。

## 需要 bestocr

script 找 `PATH` 上的 `bestocr`,再找 `~/bin/bestocr`。兩個都不能用時,它在建立任何檔案之前以 3 結束,並印出安裝與比對雜湊的指令。安裝由使用者決定。`bestocr-mcp` 是另一個程式,不能代替。

## 選項

| 選項 | 環境變數 | 說明 |
|---|---|---|
| `--engine` | `BATCH_OCR_ENGINE` | 預設 `auto`:由 bestOCR 選,失敗就換下一個。指定引擎時不會換 |
| `--dpi` | `BATCH_OCR_DPI` | 沒有給時用 bestOCR 的預設值 |
| `--lang` | | 例如 `zh-Hant,en` |
| `--math` | | 內容有數學式:`auto` 只選會輸出數學式的引擎 |
| `--document-class` | | `multi-column`、`tabular`、`mixed`:`auto` 只選會處理版面的引擎,慢很多 |
| `--priority` | | `quality`、`speed`、`balanced`:`auto` 先選哪一種 |
| `--doc-type` | | 寫進結果的文件種類,例如 `exam` |
| `--session` | `BATCH_OCR_SESSION_ID` | 記錄的名稱,預設是開始的時間,同一秒再跑時加上 `-2`、`-3`。自己取的不能用已經有的 |
| `--resume` | | 和沒有給一樣:每次都只做還沒有文字的 PDF |

`--math`、`--document-class` 與 `--priority` 只在 `auto` 時有作用。`bestocr` 不收的值會讓每份 PDF 都失敗,原因在記錄裡。`auto` 常會先選只輸出純文字的 `vision`。有數學式、多欄或表格時要給對應的選項。`vlm.*` 需要 `localhost:11434` 上的 Ollama,有些引擎第一次用時會下載模型。`bestocr list-engines` 列出這台 Mac 上能用的。

## 頁面不會送出這台 Mac

bestOCR 的 `cloud.*` 引擎會把頁面送給供應商。這個 script 不收 `cloud.*`,執行 `bestocr` 之前移除那三家的 API key,結果沒有寫引擎、或引擎不在本機引擎的名單裡,就整批停下、不使用那份文字。使用者要用雲端引擎時,請他自己直接用 `bestocr`。

## 檔案

- `<dir>/<name>.md`:整份 PDF 都辨識完才會出現。頁與頁之間是一行 `---`
- `<dir>/.batch-ocr/<session-id>/log`:記錄。`failures.log` 是第一輪失敗的,`permanent_failures.log` 是重試後仍失敗的
- `<dir>/.batch-ocr/<session-id>/text/<name>/<name>.meta.json`:用到的引擎、版本與每頁的結果
- `bestocr` 另外在 `~/.bestocr/runlog.jsonl` 記下每次執行,包含檔案的路徑

已經有內容的 `<name>.md` 不會覆寫(它是連到空檔或不存在的檔案的捷徑時算失敗),其他檔案不會刪除、改名或覆寫。`.batch-ocr` 本身是捷徑時,script 會停下(結束碼 2),不寫任何檔案。要重做某一份,先把它的 `<name>.md` 移到別的地方。

一份 PDF 失敗,就是整份沒有文字:記錄會寫原因,結束碼是 1,下次執行會從第一頁重做。

## 從 0.1.0 更新

- 要安裝 `bestocr`。不再需要 `macdoc`、`pdftoppm` 與 SSH tunnel
- `--parallel`、`--host`、`--remote-host`、`--model` 拿掉了。給了會停下並說明原因;對應的環境變數不再有作用
- 舊版留下的 `<name>.md` 算完成。`<name>/page-*.png`、`<name>/page-*.png.md` 與舊的 `.batch-ocr/` 都不再用到,也不會被動到;確認文字沒問題之後,由使用者決定要不要刪
- 舊版會漏掉重試才成功的頁面。`<name>.md` 旁邊的頁面檔案看得出缺頁時,記錄會有一行 `CHECK`,並列出頁面。只看得出這一種;舊版拆到一半的 PDF 沒有留下痕跡
- 舊版只做到一半、還沒有 `<name>.md` 的 PDF,會從頭辨識
