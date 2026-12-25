# check-marketplace

檢查一個 Claude Code marketplace 裡的每個 plugin 都裝得起來。它先跑 Claude Code 自己的 `claude plugin validate`，再補上它不檢查的部分。

## 會擋下的問題

- `marketplace.json`、`plugin.json`、hooks 或 skill 的格式不對，或 plugin 用了保留名稱、重複名稱（`claude plugin validate` 的 error）。放在其他存放庫的 plugin 會先抓下來再檢查，npm 來源的不檢查。
- `marketplace.json` 與 `plugin.json` 的版本號或名稱不同。
- `source` 指的資料夾不存在或裡面沒有 plugin，或指的存放庫、branch、資料夾讀不到。私人的存放庫也算讀不到，因為別人裝不起來。
- 移除或改名的 plugin 沒有寫進 `renames`，或 `renames` 裡原有的一行被拿掉。

最後一項是和上一個 commit 比較：PR 比的是目標分支，push 比的是推送前的 commit。所以直接推到 `main` 而漏寫 `renames` 時，只有那一次會失敗；手動執行時沒有可以比較的 commit，會寫明沒有檢查這一項。

`claude plugin validate` 的 warning，以及 `plugins/` 底下沒有收錄的資料夾，只會提醒，不會擋。

## 用在別的存放庫

新增 `.github/workflows/marketplace.yml`：

```yaml
name: marketplace
on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - uses: PsychQuant/psychquant-claude-plugins/.github/actions/check-marketplace@main
```

有 plugin 放在 submodule 裡時，`actions/checkout` 還要加上 `submodules: true`。

檢查本身只讀檔案，不執行 plugin，所以用 Linux runner 就夠。只有測試用到 Apple 的 framework，或要確認 macOS 的行為時，才另外開一個 `macos-latest` 的 job。

## 已經知道、還不能修的問題

寫在 `known`，一行一個，內容是錯誤訊息的一部分。問題修好之後，那一行沒有對應的錯誤，檢查就會失敗，提醒你把它拿掉。

```yaml
      - uses: PsychQuant/psychquant-claude-plugins/.github/actions/check-marketplace@main
        with:
          known: |
            Plugin name "claude-example" is reserved
```

## 在本機執行

需要 `claude` 與 Python 3.9 以上。`--base` 是要比較的 commit，用來找出沒有交代去向的 plugin。

```bash
python3 .github/actions/check-marketplace/check_marketplace.py . --base "$(git merge-base origin/main HEAD)"
```

測試：`python3 tests/repo/test_check_marketplace.py`
