#!/bin/bash
# inbox-install.sh — 安裝/移除 bot-inbox launchd 定時任務
#
# 泛用版：讀取 .bot-inbox-config.json 取得專案設定
#
# 用法：
#   ./inbox-install.sh [PROJECT_DIR] install    # 安裝（每 10 分鐘執行）
#   ./inbox-install.sh [PROJECT_DIR] uninstall  # 移除
#   ./inbox-install.sh [PROJECT_DIR] status     # 檢查狀態

set -euo pipefail

# 專案目錄：如果第一個參數是目錄就用它，否則用 pwd
if [ -d "${1:-}" ]; then
  # launchd 與印出的指令都需要絕對路徑
  PROJECT_DIR="$(CDPATH= cd -- "$1" && pwd)"
  shift
else
  PROJECT_DIR="$(pwd)"
fi

CONFIG_FILE="$PROJECT_DIR/.bot-inbox-config.json"
if [ ! -f "$CONFIG_FILE" ]; then
  echo "錯誤：$PROJECT_DIR 下找不到 .bot-inbox-config.json"
  echo "請先建立設定檔。範例："
  echo '{'
  echo '  "telegram_group_id": "-XXXXXXXXXX",'
  echo '  "github_repo": "owner/repo",'
  echo '  "members": [{"name": "Alice", "user_id": 12345}],'
  echo '  "bot_user_id": 67890,'
  echo '  "offset_file": ".bot-inbox-offset",'
  echo '  "pending_file": ".bot-inbox-pending.json"'
  echo '}'
  exit 1
fi

# 從 config 讀取設定：檔名、鍵與預設值都是參數，不寫進程式碼；-I 不從目前的資料夾載入模組，-X utf8 不看語系（#215）
read_config() {
  python3 -I -X utf8 -c 'import json, sys; print(json.load(open(sys.argv[1], "rb")).get(sys.argv[2], sys.argv[3]))' "$CONFIG_FILE" "$1" "$2" 2>/dev/null || echo "$2"
}

# 相對路徑從專案資料夾算起，和在專案裡執行的 inbox-daemon.sh 一樣；絕對路徑照原樣用（#238）
in_project() {
  case "$1" in
    /*) printf '%s\n' "$1" ;;
    *)  printf '%s\n' "$PROJECT_DIR/$1" ;;
  esac
}

OFFSET_FILE=$(in_project "$(read_config "offset_file" ".bot-inbox-offset")")
PENDING_FILE=$(in_project "$(read_config "pending_file" ".bot-inbox-pending.json")")
LOG_FILE=$(in_project "$(read_config "log_file" ".bot-inbox-daemon.log")")

# 用專案名稱產生唯一的 plist 名；固定語系，因為名稱在每個語系都要相同
PROJECT_SLUG=$(basename -- "$PROJECT_DIR" | LC_ALL=en_US.UTF-8 tr '[:upper:]' '[:lower:]' | LC_ALL=C tr ' ' '-')
PLIST_NAME="com.bot-inbox.${PROJECT_SLUG}"
PLIST_PATH="$HOME/Library/LaunchAgents/${PLIST_NAME}.plist"

# daemon 腳本：plugin 目錄下的 scripts/inbox-daemon.sh
PLUGIN_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
INSTALL_SCRIPT="$PLUGIN_DIR/$(basename -- "$0")"
DAEMON_SCRIPT="$PLUGIN_DIR/inbox-daemon.sh"

INTERVAL=600  # 10 分鐘

# 用完整的名稱問：在清單裡找字，會把 a 當成已安裝的 ab（#219）
is_loaded() {
  launchctl list "$PLIST_NAME" >/dev/null 2>&1
}

# 印出可以貼上執行的指令。用 C 語系：bash 3.2 在 UTF-8 語系只跳脫「王」這種字的一部分位元組
print_command() {
  (LC_ALL=C; printf '%q ' "$@"; echo)
}

# plist 裡的腳本路徑；讀不出來就什麼都不印
installed_script() {
  python3 -I -X utf8 -c 'import plistlib, sys; print(plistlib.load(open(sys.argv[1], "rb"))["ProgramArguments"][0])' "$PLIST_PATH" 2>/dev/null || true
}

install() {
  echo "安裝 bot-inbox 定時任務..."
  echo "  專案: $PROJECT_DIR"
  echo "  Plist: $PLIST_NAME"

  # 確認 daemon 腳本存在且可執行
  if [ ! -f "$DAEMON_SCRIPT" ]; then
    echo "錯誤：找不到 $DAEMON_SCRIPT"
    exit 1
  fi
  chmod +x "$DAEMON_SCRIPT"

  # launchd 不讀 shell 的設定，原生安裝的 claude 所在的 ~/.local/bin 不在它的 PATH：把現在找得到的那個寫進 plist（#227）
  local claude
  claude="$(type -P claude || true)"
  if [ -z "$claude" ]; then
    echo "錯誤：PATH 裡找不到 claude，背景檢查需要它。請先安裝 Claude Code，或在找得到 claude 的終端機再執行一次"
    exit 1
  fi
  claude="$(CDPATH= cd -- "$(dirname -- "$claude")" && pwd)"

  # launchd 打不開 log 時，背景檢查說明原因的那一行會遺失，所以先試著打開（#238）。沒有人讀的 pipe 打開時會一直等，所以不收
  if [ -p "$LOG_FILE" ] || ! (umask 077; : >> "$LOG_FILE") 2>/dev/null; then
    echo "錯誤：log_file（$LOG_FILE）不是可以寫入的檔案，或它的資料夾不存在"
    exit 1
  fi

  # 如果已存在，先卸載
  if is_loaded; then
    echo "偵測到已安裝，先卸載..."
    launchctl bootout "gui/$(id -u)" "$PLIST_PATH" 2>/dev/null || true
  fi

  # 產生 plist：路徑與檔名只當作文字，由 plistlib 跳脫（#219）
  mkdir -p "$(dirname "$PLIST_PATH")"
  python3 -I -X utf8 - "$PLIST_PATH" "$PLIST_NAME" "$DAEMON_SCRIPT" "$PROJECT_DIR" "$LOG_FILE" "$INTERVAL" "$HOME" "$claude" <<'PY'
import plistlib
import sys

path, label, script, project, log, interval, home, claude = sys.argv[1:]
task = plistlib.dumps({
    'Label': label,
    'ProgramArguments': [script, project],
    'StartInterval': int(interval),
    'WorkingDirectory': project,
    'StandardOutPath': log,
    'StandardErrorPath': log,
    'EnvironmentVariables': {'PATH': f'{claude}:/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin', 'HOME': home},
    'RunAtLoad': False,
    'Nice': 10,
}, sort_keys=False)
with open(path, 'wb') as file:
    file.write(task)
PY

  # 載入
  launchctl bootstrap "gui/$(id -u)" "$PLIST_PATH"

  echo ""
  echo "已安裝！每 ${INTERVAL} 秒（$(( INTERVAL / 60 )) 分鐘）檢查一次"
  echo "Plist: $PLIST_PATH"
  echo "Log:   $LOG_FILE"
  echo ""
  echo "管理指令："
  echo "  狀態：  $(print_command "$INSTALL_SCRIPT" "$PROJECT_DIR" status)"
  echo "  移除：  $(print_command "$INSTALL_SCRIPT" "$PROJECT_DIR" uninstall)"
  echo "  手動跑：$(print_command "$DAEMON_SCRIPT" "$PROJECT_DIR")"
  echo ""
  echo "更新 plugin 之後要再執行一次 install：定時任務記的是這個版本的腳本路徑"
}

uninstall() {
  echo "移除 bot-inbox 定時任務 ($PLIST_NAME)..."

  if is_loaded; then
    launchctl bootout "gui/$(id -u)" "$PLIST_PATH" 2>/dev/null || true
    echo "已從 launchd 卸載"
  else
    echo "launchd 中沒有找到此任務"
  fi

  if [ -f "$PLIST_PATH" ]; then
    rm "$PLIST_PATH"
    echo "已刪除 $PLIST_PATH"
  fi

  echo "完成"
}

status() {
  echo "=== Bot Inbox Daemon 狀態 ==="
  echo "專案: $PROJECT_DIR"
  echo ""

  # launchd 狀態
  if is_loaded; then
    echo "launchd: 已安裝（每 $(( INTERVAL / 60 )) 分鐘）"
    launchctl list "$PLIST_NAME" 2>/dev/null || true
  else
    echo "launchd: 未安裝"
  fi
  echo ""

  # Plist
  if [ -f "$PLIST_PATH" ]; then
    echo "Plist:   $PLIST_PATH"
    if [ "$(installed_script)" != "$DAEMON_SCRIPT" ]; then
      echo "         裡面的腳本路徑不是這個版本的，請重新執行 install"
    fi
  else
    echo "Plist:   不存在"
  fi

  # Offset
  if [ -f "$OFFSET_FILE" ]; then
    echo "Offset:  $(cat "$OFFSET_FILE")"
  else
    echo "Offset:  (未初始化)"
  fi

  # Pending
  if [ -f "$PENDING_FILE" ]; then
    ITEMS=$(python3 -I -X utf8 -c 'import json, sys; print(len(json.load(open(sys.argv[1], "rb")).get("items", [])))' "$PENDING_FILE" 2>/dev/null || echo "?")
    echo "Pending: $ITEMS 個待審核項目"
  else
    echo "Pending: (無)"
  fi

  # Log 最後幾行
  if [ -d "$LOG_FILE" ]; then
    echo "Log:     錯誤：log_file 是資料夾，背景檢查不會執行"
  elif [ -f "$LOG_FILE" ]; then
    echo ""
    echo "=== 最近 Log ==="
    tail -5 "$LOG_FILE"
  fi
}

case "${1:-}" in
  install)   install ;;
  uninstall) uninstall ;;
  status)    status ;;
  *)
    echo "用法: $0 [PROJECT_DIR] {install|uninstall|status}"
    echo ""
    echo "  install    安裝 launchd 定時任務（每 10 分鐘）"
    echo "  uninstall  移除定時任務"
    echo "  status     檢查狀態"
    echo ""
    echo "PROJECT_DIR 預設為目前目錄，需含 .bot-inbox-config.json"
    exit 1
    ;;
esac
