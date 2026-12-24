---
description: 顯示最近一次或指定 batch-ocr session 的進度(完成、失敗、還沒做的份數與預估時間)
argument-hint: "<directory-of-pdfs> [session-id]"
allowed-tools: Read, Glob
---

# /batch-ocr-status

顯示 batch-ocr session 的進度。

## 使用方式

```
/batch-ocr-status /path/to/pdfs                  # 最近 session
/batch-ocr-status /path/to/pdfs 20260507-143012  # 指定 session
```

每個 session 的記錄都在 PDF 資料夾裡。使用者沒有給資料夾時,先問是哪一個。

讀記錄之前先找捷徑,它會讓你讀到資料夾外面的檔案。資料夾寫成完整的路徑(不用 `~`、`$HOME`),用單引號包住(路徑裡的 `'` 寫成 `'\''`):

```bash
find '<directory-of-pdfs>/.batch-ocr' -maxdepth 2 -type l
```

- 沒有印出東西:照下面做。說找不到 `.batch-ocr` 時,這個資料夾還沒有執行過
- 印出 `.batch-ocr` 本身時停下,不讀裡面的任何檔案。告訴使用者它是捷徑,`batch-ocr.sh` 也不會用它,要先移走
- 印出某個 session 的資料夾或它的 `log` 時,不讀那一個,並告訴使用者。使用者指定的就是它時停下

沒有給 session-id 時,用最近開始的那一個:

1. 用 Glob 找 `<directory-of-pdfs>/.batch-ocr/*/log`
2. 每個 `log` 只讀第一行,行首是開始的時間
3. 用時間最晚的那一個。不看 session 的名稱:使用者可以用 `--session` 自己取。時間相同時,用名稱後面編號最大的(`-10` 比 `-2` 大,沒有編號的最小)

## 做法

讀 `<directory-of-pdfs>/.batch-ocr/<session-id>/log`。每一行開頭是時間,後面是:

| 記錄 | 意思 |
|---|---|
| `PDFs: 77 in the folder, 3 done before, 74 to read` | 資料夾裡的份數、先前已完成的、這次要做的 |
| `START: a.pdf` | 開始辨識。後面還沒有結果的那一份就是現在這一份 |
| `OK: a.pdf (vision)` | 完成,括號裡是用到的引擎 |
| `KEPT: a.pdf — …` | 辨識時有人寫了 `a.md`,保留那一份 |
| `FAIL: a.pdf — …` | 失敗與原因 |
| `Retry round: 1 PDF(s)` | 第一輪失敗的份數。這一行之後是重試 |
| `CHECK: a.md can lack pages: …` | 舊版留下的 `a.md` 可能缺頁 |
| `STOP: a.pdf …` | 用到了不在這台 Mac 上的引擎,整批停下 |
| `NOTE: …` | 設了已經沒有作用的環境變數 |
| `Session … ended: …` | 跑完了,後面是總計。沒有這一行就是還在跑,或中途被停掉 |
| `  /path/to/pdfs/a.pdf` | 在 `Session … ended` 之後:重試後仍然失敗的 PDF,一行一份 |
| `Run /batch-ocr-resume …` | 再跑一次要用的指令與資料夾 |

沒有時間的行是 `bestocr` 自己印的。

0.1.0 的記錄是每頁一行(`OK: …page-1.png`、`FAIL: …`),份數以頁計。

## 報表內容

```
Session: 20260507-143012
Input directory: /path/to/pdfs
PDFs total:      77
Done before:     3
Done:            59 / 74
Failed so far:   3   (第一輪的失敗會在最後重試)
Current:         b.pdf
Started:         2026-05-07 14:30:12
Last activity:   2026-05-07 15:45:33
ETA:             ~18 min (elapsed / 已有結果的份數 × 剩下的份數)
```
