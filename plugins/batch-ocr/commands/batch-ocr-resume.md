---
description: 對同一個 PDF 資料夾再跑一次,只辨識失敗或還沒做完的 PDF
argument-hint: "<directory-of-pdfs> [--engine auto] [--lang zh-Hant,en] [--math] [--document-class tabular] [--dpi 150]"
allowed-tools: Read, Glob
---

# /batch-ocr-resume

對先前跑過 `/batch-ocr` 的 PDF 資料夾,辨識還沒有文字的 PDF。

## 使用方式

```
/batch-ocr-resume /path/to/pdfs                       # 由 bestOCR 選引擎
/batch-ocr-resume /path/to/pdfs --engine tesseract    # 上次用了哪些選項,這次也要給;也可以換一個引擎試
```

參數是 PDF 資料夾,不是 session-id:哪些 PDF 沒做完,看資料夾裡有沒有 `<name>.md` 就知道。使用者沒有給資料夾時,先問是哪一個,不要執行。

執行 script。先把資料夾寫成完整的路徑(不用 `~`、`$HOME`),再用單引號包成一個參數(路徑裡的 `'` 寫成 `'\''`):

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/batch-ocr.sh" --resume $ARGUMENTS
```

- 結束碼 2 是參數、資料夾或 session 不能用,什麼都還沒做。把 script 說的原因告訴使用者。
- 結束碼 3 是沒有可用的 `bestocr`,什麼都還沒做。把 script 印出的安裝方式給使用者看,由使用者決定要不要裝。
- PDF 很多時會跑很久,在背景執行。用 `/batch-ocr-status <directory-of-pdfs>` 看進度。

## 行為

- 只跑沒有 `<name>.md` 的 PDF,每一份都從第一頁開始。它和再跑一次 `/batch-ocr` 做的事相同
- 記錄寫入新的 `<directory-of-pdfs>/.batch-ocr/<session-id>/log`。先前 session 的記錄不會更動,也不會被讀取
- 已經有的 `<name>.md` 不會覆寫。要重做某一份,請使用者先把它的 `<name>.md` 移到別的地方
