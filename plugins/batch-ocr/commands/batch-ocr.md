---
description: 用 bestOCR 辨識整個資料夾的 PDF,每份 PDF 產生一個 Markdown;已完成的跳過,失敗的重試一次
argument-hint: "<directory-of-pdfs> [--engine auto] [--lang zh-Hant,en] [--math] [--document-class tabular] [--dpi 150]"
allowed-tools: Read, Glob
---

# /batch-ocr

用 [bestOCR](https://github.com/bestLocalAI/bestOCR) 的 `bestocr` 辨識資料夾裡的每一份 PDF,在旁邊寫出 `<name>.md`。只用這台 Mac 上的引擎,不會把頁面送出去。完整說明見 `skills/batch-ocr/SKILL.md`。

## 使用方式

```
/batch-ocr /path/to/pdfs                          # 由 bestOCR 選引擎
/batch-ocr /path/to/pdfs --math                   # 內容有數學式
/batch-ocr /path/to/pdfs --engine vlm.glm-ocr     # 指定引擎
```

執行 script。先把資料夾寫成完整的路徑(不用 `~`、`$HOME`),再用單引號包成一個參數(路徑裡的 `'` 寫成 `'\''`):

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/batch-ocr.sh" $ARGUMENTS
```

- 結束碼 2 是參數、資料夾或 session 不能用,什麼都還沒做。把 script 說的原因告訴使用者。
- 結束碼 3 是沒有可用的 `bestocr`,什麼都還沒做。把 script 印出的安裝方式給使用者看,由使用者決定要不要裝。
- PDF 很多時會跑很久,在背景執行。用 `/batch-ocr-status <directory-of-pdfs>` 看進度。
- 有失敗的 PDF 時,用 `/batch-ocr-resume <directory-of-pdfs>` 再跑一次。
