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
  GIVEN_DIR="$(CDPATH= cd -- "$1" && pwd)"
  shift
else
  GIVEN_DIR="$(pwd)"
fi
# launchd 與印出的指令都需要絕對路徑。問系統，不問 bash：捷徑之後可能指到別的專案，bash 也會照打進去的大小寫（#245）
PROJECT_DIR="$(cd -- "$GIVEN_DIR" && /bin/pwd -P)"

# 給人看的名稱：控制字元換成空白，名稱裡的換行才不會多出一行、看起來像腳本給的指令（#256）。
# 用 C 語系逐個位元組看；\xc2\x80–\xc2\x9f 是 U+0080–U+009F，\xe2\x80\xa8 與 \xe2\x80\xa9 是另外兩種換行
shown() {
  (
    LC_ALL=C
    text="${1//[[:cntrl:]]/ }"
    text="${text//$'\xc2'[$'\x80'-$'\x9f']/ }"
    printf '%s' "${text//$'\xe2\x80'[$'\xa8\xa9']/ }"
  )
}

CONFIG_FILE="$PROJECT_DIR/.bot-inbox-config.json"
if [ ! -f "$CONFIG_FILE" ]; then
  echo "錯誤：$(shown "$PROJECT_DIR") 下找不到 .bot-inbox-config.json"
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

AGENTS="$HOME/Library/LaunchAgents"
# 任務名稱用專案完整路徑的雜湊，和 inbox-daemon.sh 的 lock 相同，所以同名的專案各有自己的任務（#245）
PLIST_NAME="com.bot-inbox.$(cd -- "$PROJECT_DIR" && python3 -I -c 'import hashlib, os; print(hashlib.sha256(os.getcwdb()).hexdigest())')"
PLIST_PATH="$AGENTS/$PLIST_NAME.plist"
# 較早的版本用資料夾或捷徑的名稱取的名字；固定語系，因為名稱在每個語系都要相同
OLD_NAME="com.bot-inbox.$(basename -- "$GIVEN_DIR" | LC_ALL=en_US.UTF-8 tr '[:upper:]' '[:lower:]' | LC_ALL=C tr ' ' '-')"

# daemon 腳本：plugin 目錄下的 scripts/inbox-daemon.sh
PLUGIN_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
INSTALL_SCRIPT="$PLUGIN_DIR/$(basename -- "$0")"
DAEMON_SCRIPT="$PLUGIN_DIR/inbox-daemon.sh"

INTERVAL=600  # 10 分鐘

# 用完整的名稱問：在清單裡找字，會把 a 當成已安裝的 ab（#219）
is_loaded() {
  launchctl list "$1" >/dev/null 2>&1
}

# 印出可以貼上執行的指令。用 C 語系：bash 3.2 在 UTF-8 語系只跳脫「王」這種字的一部分位元組
print_command() {
  (LC_ALL=C; printf '%q ' "$@"; echo)
}

# 其他的 bot-inbox 任務屬於誰。看 plist 記的專案資料夾，不看名稱：同名的專案會有同一個舊名稱（#245）。
# TASKS 是這個專案的任務：現在的名稱，以及用舊名稱安裝的。別的任務都不動；和這個專案有關的，原因放在 NOTES
TASKS=("$PLIST_NAME")
NOTES=""
find_tasks() {
  local kind name folder labels left kept complete=""
  while IFS= read -r -d '' kind && IFS= read -r -d '' name && IFS= read -r -d '' folder && IFS= read -r -d '' labels; do
    left="$(shown "$name") 的 plist"
    # plist 寫的那個任務不是它的時候，指令不移除那個任務；launchd 裡有的話就說出來，因為刪了 plist 它還在
    kept=""
    case "$kind" in
      renamed)        [[ " $labels " == *" label "* ]] || kept="$folder" ;;
      unknown | gone) [[ " $labels " == *" file "* ]] || kept="$name" ;;
    esac
    if [ -n "$kept" ]; then
      is_loaded "$kept" && kept="（launchd 裡有叫 $(shown "$kept") 的任務，指令不移除它，因為別的 plist 或這個專案也用到這個名稱）" || kept=""
    fi
    case "$kind" in
      own)     TASKS+=("$name") ;;
      other)   NOTES+="$(shown "$name") 是另一個同名專案（$(shown "$folder")）的任務，沒有動它"$'\n' ;;
      renamed) NOTES+="$left 裡寫的任務名稱是 $(shown "$folder")，和檔名不同，看不出是哪個專案的背景檢查，沒有動它。確定不需要時，用下面的指令移除${kept}："$'\n'"$(removal "$name" "$labels" "$folder")"$'\n' ;;
      unknown) NOTES+="$left 讀不出是哪個專案的背景檢查，沒有動它。確定不需要時，用下面的指令移除${kept}："$'\n'"$(removal "$name" "$labels")"$'\n' ;;
      gone)    NOTES+="$(shown "$name") 的專案資料夾（$(shown "$folder")）現在找不到，沒有動它。專案已經搬走或刪除時，用下面的指令移除${kept}："$'\n'"$(removal "$name" "$labels")"$'\n' ;;
      missing)
        if ! is_loaded "$name"; then
          :
        elif [ -n "$folder" ]; then
          NOTES+="launchd 裡有 $(shown "$name")，它的 plist 已經不在，但 $(shown "$folder").plist 也寫這個名稱，任務可能是它的，所以沒有動它"$'\n'
        else
          NOTES+="launchd 裡有 $(shown "$name")，但它的 plist 已經不在，看不出是哪個專案的，沒有動它。確定不需要時，用下面的指令移除："$'\n'"$(removal "$name" "$labels")"$'\n'
        fi ;;
      end)     complete=1 ;;
    esac
  done < <(python3 -I -X utf8 - "$AGENTS" "$PROJECT_DIR" "$PLIST_NAME" "$OLD_NAME" <<'PY'
import os
import plistlib
import sys

agents, project, present, old = sys.argv[1:]
tasks = {}      # the name of each plist, and what is in it
for file in sorted(os.listdir(agents)) if os.path.isdir(agents) else []:
    name, end = os.path.splitext(file)
    if end == '.plist':
        path = os.path.join(agents, file)
        tasks[name] = None
        try:
            if os.path.isfile(path):        # not a pipe, which would wait for a writer
                with open(path, 'rb') as plist:
                    tasks[name] = plistlib.load(plist)
        except Exception:       # whatever is in the file: nobody knows whose it is
            pass


def label_of(name):
    """The label in a plist when launchctl can take it. launchd knows a task by its label, not by the name of the plist."""
    label = tasks[name].get('Label') if isinstance(tasks[name], dict) else None
    # not an empty label: "launchctl bootout gui/501/" ends the whole login session
    return label if isinstance(label, str) and label and set(label).isdisjoint('/\0') else None


def say(*texts):
    sys.stdout.buffer.write(b''.join(os.fsencode(text) + b'\0' for text in texts))


def plists_with(label, name):
    """The other plists that give a task this label."""
    return [other for other in tasks if other != name and label_of(other) == label]


def is_of_another(label, name):
    """Whether the task with this label belongs to a plist other than the one with this name, or to the present task."""
    if label == name == label_of(name):     # a copy of this plist does not take its task away
        return False
    file = os.path.join(agents, f'{label}.plist')
    # a disk that ignores the letter case finds the plist itself
    has_the_name = os.path.exists(file) and not os.path.samefile(file, os.path.join(agents, f'{name}.plist'))
    return label == present or has_the_name or bool(plists_with(label, name))


for name, task in tasks.items():
    if not name.startswith('com.bot-inbox.') or name == present:
        continue
    label = label_of(name)
    try:
        # a task that runs something else is none of ours
        ours = os.path.basename(task['ProgramArguments'][0]) == 'inbox-daemon.sh' and label == name
        folder = task['WorkingDirectory'] if ours else None
    except Exception:
        folder = None
    # launchd has the task under the name of the file, too, when the label was changed after it took the plist
    labels = ' '.join(which for which, one in (('file', name), ('label', label)) if one and not is_of_another(one, name))
    if label not in (None, name):
        kind, folder = 'renamed', label
    elif not isinstance(folder, str) or not os.path.isabs(folder) or '\0' in folder:       # NUL ends a text for `read` above
        kind, folder = 'unknown', ''
    elif not os.path.isdir(folder):
        kind = 'gone'
    else:
        kind = 'own' if os.path.samefile(folder, project) else 'other'
    if kind in ('own', 'gone') or name == old:
        say(kind, name, folder, labels)
if old != present and not os.path.exists(os.path.join(agents, f'{old}.plist')):
    say('missing', old, ''.join(plists_with(old, old)[:1]), 'file')      # when launchd has it, which only the script asks
say('end', '', '', '')
PY
  )
  if [ -z "$complete" ]; then
    echo "錯誤：讀不完 $(shown "$AGENTS") 裡的 plist，所以沒有繼續。上面若有 Python 的訊息，原因在它的最後一行"
    exit 1
  fi
}

# 用名稱指任務，不用 plist：plist 可能讀不出來，或已經不在。$1 是檔名；launchd 用 plist 裡的名稱認任務，和檔名不同時放在 $3。
# $2 說哪些名稱的任務是這個 plist 的：file 是檔名，label 是 $3。不在裡面的，是這個專案現在的任務，或另一個 plist 的任務，
# 所以只刪這個 plist，不移除別人的任務
removal() {
  local label="${3:-$1}" by_file=""
  # plist 裡的名稱是載入之後才改的時候，launchd 裡還是檔名那一個（#256）
  if [[ " $2 " == *" file "* ]] && { [ "$label" = "$1" ] || is_loaded "$1"; }; then
    by_file=1
  fi
  if [ "$label" != "$1" ] && [[ " $2 " == *" label "* ]] && { [ -z "$by_file" ] || is_loaded "$label"; }; then
    printf '    %s\n' "$(print_command launchctl bootout "gui/$(id -u)/$label")"
  fi
  if [ -n "$by_file" ]; then
    printf '    %s\n' "$(print_command launchctl bootout "gui/$(id -u)/$1")"
  fi
  if [ -f "$AGENTS/$1.plist" ]; then
    printf '    %s\n' "$(print_command rm "$AGENTS/$1.plist")"
  fi
}

print_notes() {
  if [ -n "$NOTES" ]; then
    printf '\n%s' "$NOTES"
  fi
}

# 正在檢查的任務要等它結束才會卸載，所以看的是任務還在不在，不是 bootout 的結束碼
unload() {
  local n
  launchctl bootout "gui/$(id -u)/$1" 2>/dev/null || true
  for n in {1..60}; do
    if ! is_loaded "$1"; then
      echo "已從 launchd 卸載 $(shown "$1")"
      return 0
    fi
    sleep 0.5
  done
  echo "launchd 沒有卸載 $(shown "$1")，它的 plist 沒有刪除。請再試一次，或用這個指令看原因："
  echo "    $(print_command launchctl bootout "gui/$(id -u)/$1")"
  return 1
}

remove_task() {
  if is_loaded "$1"; then
    unload "$1" || return 1
  fi
  if [ -f "$AGENTS/$1.plist" ]; then
    rm -- "$AGENTS/$1.plist" || return 1
    echo "已刪除 $(shown "$AGENTS/$1.plist")"
  fi
}

# plist 裡的腳本路徑；讀不出來就什麼都不印
installed_script() {
  python3 -I -X utf8 -c 'import plistlib, sys; print(plistlib.load(open(sys.argv[1], "rb"))["ProgramArguments"][0])' "$PLIST_PATH" 2>/dev/null || true
}

install() {
  echo "安裝 bot-inbox 定時任務..."
  echo "  專案: $(shown "$PROJECT_DIR")"
  echo "  Plist: $PLIST_NAME"

  # 確認 daemon 腳本存在且可執行
  if [ ! -f "$DAEMON_SCRIPT" ]; then
    echo "錯誤：找不到 $(shown "$DAEMON_SCRIPT")"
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
    echo "錯誤：log_file（$(shown "$LOG_FILE")）不是可以寫入的檔案，或它的資料夾不存在"
    exit 1
  fi

  # 如果已存在，先卸載
  if is_loaded "$PLIST_NAME"; then
    echo "偵測到已安裝，先卸載..."
    unload "$PLIST_NAME" || exit 1
  fi

  # 產生 plist：路徑與檔名只當作文字，由 plistlib 跳脫（#219）。用二進位格式：plistlib 寫 XML 時會把名稱裡的 CR 換成 LF，也不收大部分的控制字元（#252）
  mkdir -p "$(dirname "$PLIST_PATH")"
  # 專案路徑只放在 WorkingDirectory：同一台 Mac 的其他帳號列得出程式的參數。「.」就是那個資料夾；
  # 沒有參數時，腳本會先看環境變數 CLAUDE_PROJECT_DIR（#245）
  python3 -I -X utf8 - "$PLIST_PATH" "$PLIST_NAME" "$DAEMON_SCRIPT" "$PROJECT_DIR" "$LOG_FILE" "$INTERVAL" "$HOME" "$claude" <<'PY'
import plistlib
import sys

path, label, script, project, log, interval, home, claude = sys.argv[1:]
task = plistlib.dumps({
    'Label': label,
    'ProgramArguments': [script, '.'],
    'StartInterval': int(interval),
    'WorkingDirectory': project,
    'StandardOutPath': log,
    'StandardErrorPath': log,
    'EnvironmentVariables': {'PATH': f'{claude}:/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin', 'HOME': home},
    'RunAtLoad': False,
    'Nice': 10,
}, fmt=plistlib.FMT_BINARY, sort_keys=False)
with open(path, 'wb') as file:
    file.write(task)
PY

  # 載入
  if ! launchctl bootstrap "gui/$(id -u)" "$PLIST_PATH"; then
    echo "launchd 沒有載入新的任務，請再執行一次 install"
    if [ ${#TASKS[@]} -gt 1 ]; then
      # 下次登入時 launchd 會載入資料夾裡的每一個 plist，留著就會有兩個任務
      rm -- "$PLIST_PATH"
      echo "用舊名稱安裝的任務沒有動"
    fi
    exit 1
  fi

  # 新的任務載入之後才移除舊名稱的，所以載入失敗時舊的還在（#245）
  local name failed=""
  for name in "${TASKS[@]:1}"; do
    echo "這個專案有用舊名稱安裝的任務，換成新的..."
    remove_task "$name" || failed=1
  done

  echo ""
  echo "已安裝！每 ${INTERVAL} 秒（$(( INTERVAL / 60 )) 分鐘）檢查一次"
  echo "Plist: $(shown "$PLIST_PATH")"
  echo "Log:   $(shown "$LOG_FILE")"
  echo ""
  echo "管理指令："
  echo "  狀態：  $(print_command "$INSTALL_SCRIPT" "$PROJECT_DIR" status)"
  echo "  移除：  $(print_command "$INSTALL_SCRIPT" "$PROJECT_DIR" uninstall)"
  echo "  手動跑：$(print_command "$DAEMON_SCRIPT" "$PROJECT_DIR")"
  echo ""
  echo "更新 plugin 之後要再執行一次 install：定時任務記的是這個版本的腳本路徑"
  print_notes
  [ -z "$failed" ]
}

uninstall() {
  echo "移除 bot-inbox 定時任務..."
  echo "  專案: $(shown "$PROJECT_DIR")"

  local name removed="" failed=""
  for name in "${TASKS[@]}"; do
    if is_loaded "$name" || [ -f "$AGENTS/$name.plist" ]; then
      remove_task "$name" || failed=1
      removed=1
    fi
  done
  if [ -z "$removed" ]; then
    echo "沒有找到這個專案的任務"
  fi

  if [ -z "$failed" ]; then
    echo "完成"
  fi
  print_notes
  [ -z "$failed" ]
}

status() {
  echo "=== Bot Inbox Daemon 狀態 ==="
  echo "專案: $(shown "$PROJECT_DIR")"
  echo ""

  # launchd 狀態
  local name loaded="" plist=""
  for name in "${TASKS[@]}"; do
    if is_loaded "$name"; then
      loaded=1
      echo "launchd: 已安裝（每 $(( INTERVAL / 60 )) 分鐘）"
      launchctl list "$name" 2>/dev/null || true
    fi
  done
  if [ -z "$loaded" ]; then
    echo "launchd: 未安裝"
  fi
  echo ""

  # Plist
  for name in "${TASKS[@]}"; do
    if [ -f "$AGENTS/$name.plist" ]; then
      plist=1
      echo "Plist:   $(shown "$AGENTS/$name.plist")"
      if [ "$name" != "$PLIST_NAME" ]; then
        echo "         這是較早的版本取的名稱，請重新執行 install 換成新的"
      elif [ "$(installed_script)" != "$DAEMON_SCRIPT" ]; then
        echo "         裡面的腳本路徑不是這個版本的，請重新執行 install"
      fi
    fi
  done
  if [ -z "$plist" ]; then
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

  print_notes
}

case "${1:-}" in
  install)   find_tasks; install ;;
  uninstall) find_tasks; uninstall ;;
  status)    find_tasks; status ;;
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
