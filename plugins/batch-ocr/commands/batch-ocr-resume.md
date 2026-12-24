---
description: 對同一個 PDF 資料夾重跑 OCR 失敗或還沒做完的頁面,再重新合併
argument-hint: "<directory-of-pdfs> [--parallel N] [--host kyle] [--model glm-ocr]"
allowed-tools: Read, Glob
---

# /batch-ocr-resume

對先前跑過 `/batch-ocr` 的 PDF 資料夾,重跑還沒有文字的頁面。

## 使用方式

```
/batch-ocr-resume /path/to/pdfs                        # 全部 default
/batch-ocr-resume /path/to/pdfs --host localhost:11434 # 上次用了哪些選項,這次也要給
```

參數是 PDF 資料夾,不是 session-id:哪些頁面沒做完,看資料夾裡的檔案就知道。使用者沒有給資料夾時,先問是哪一個,不要執行。

執行 script。先把資料夾寫成完整的路徑(不用 `~`、`$HOME`),再用單引號包成一個參數(路徑裡的 `'` 寫成 `'\''`):

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/batch-ocr.sh" --resume $ARGUMENTS
```

## 行為

- 只跑沒有對應 `.md` 的頁面,已經成功的不重跑;還沒拆頁或只拆到一半的 PDF 會先拆
- 重新合併每個 PDF 的 `<name>.md`
- 記錄寫入新的 `<directory-of-pdfs>/.batch-ocr/<session-id>/log`。先前 session 的記錄不會更動,也不會被讀取
