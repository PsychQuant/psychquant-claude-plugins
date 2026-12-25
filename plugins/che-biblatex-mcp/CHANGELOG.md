# Changelog

## 0.4.1 (2026-12-25)

- wrapper 下載到暫存檔，檢查是程式、比對公布的 SHA-256，再換上；讀不到公布的 SHA-256 時照樣安裝，並說明沒有比對；不再需要 `gh`，並寫明要裝的 binary 版本（#183）。
- plugin 更新前就開著的 session 不再把較新的 binary 換回舊版（#183）。
- binary 沒有換，仍是 0.4.0。

## 0.4.0 (2026-07-22)

- 首次上 marketplace（binary 沿用既有 v0.4.0 release；收掉散裝 user-scope 通道）。
