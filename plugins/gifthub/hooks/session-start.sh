#!/bin/bash
# GiftHub SessionStart hook — detect GiftHub config and inject context

# v0.4.0: detect v2 layout (.claude/.gfs/config.json) first, fallback to v1 (.gfh.json)
# 任一存在即視為 GiftHub-enabled repo
if [ -f ".claude/.gfs/config.json" ]; then
  GFH_LAYOUT="v2"
  GFH_CONFIG=".claude/.gfs/config.json"
elif [ -f ".gfh.json" ]; then
  GFH_LAYOUT="v1"
  GFH_CONFIG=".gfh.json"
else
  exit 0
fi

GFH_BIN="$HOME/bin/gfh"
GFH_REPO="PsychQuant/GiftHub"
UPDATE_MSG=""

# Prints the latest version of repository $1, or nothing. Not api.github.com: its limit for callers without a login is
# shared by everyone behind one address (#170)
latest_version() {
    # -L: a renamed or transferred repository answers with its new name first, and only then with the tag
    curl -sIL --max-time 5 "https://github.com/$1/releases/latest" 2>/dev/null |
        sed -nE 's|^[Ll]ocation: .*/releases/tag/v([0-9]+\.[0-9]+\.[0-9]+)[[:space:]]*$|\1|p' | tail -1
}

# Sets RELEASE_CMD, the one-line command that installs version $3 of asset $2 of repository $1 at $4, and RELEASE_NOTE.
# It downloads to a new file, checks the SHA-256, then renames. Writing into the installed file keeps its inode, and
# macOS then kills every server started from it while an older one runs (#171).
# Plugins are installed one by one: keep this function identical in all hooks (tests/binary-install checks it).
set_release_command() {
    local url="https://github.com/$1/releases/latest/download/$2" sum="" check="" dir dest
    # In the C locale, because in a UTF-8 one bash 3.2 escapes only some bytes of a character such as 王, and the
    # command is broken once it was read as text
    dir=$(LC_ALL=C; printf '%q' "$(dirname "$4")")
    dest=$(LC_ALL=C; printf '%q' "$4")
    if [[ "$3" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        url="https://github.com/$1/releases/download/v$3/$2"
        # Not api.github.com: its limit for callers without a login is shared by everyone behind one address (#170)
        sum=$(curl -fsSL --max-time 5 "$url.sha256" 2>/dev/null | grep -oE '^[0-9a-f]{64}' | head -1)
        [[ -n "$sum" ]] || sum=$(curl -fsSL --max-time 5 "https://github.com/$1/releases/expanded_assets/v$3" 2>/dev/null |
            awk -v asset="/releases/download/v$3/$2\"" '
                index($0, "/releases/download/") { found = index($0, asset) }
                found && match($0, /sha256:[0-9a-f]+/) { print substr($0, RSTART + 7, RLENGTH - 7); exit }' |
            grep -xE '[0-9a-f]{64}')
    fi
    RELEASE_NOTE=""
    if [[ -n "$sum" ]]; then
        check="shasum -a 256 -c - <<< \"$sum  \$f\" && "
    else
        RELEASE_NOTE=$'\n   The download is not checked: its published SHA-256 could not be read.'
    fi
    # zsh does not run the EXIT trap of a subshell that a signal ends, so the signals are named too
    RELEASE_CMD="mkdir -p $dir && ( f=\$(mktemp $dest.XXXXXX) && trap 'rm -f \"\$f\"' EXIT HUP INT TERM && curl -fsSL $url -o \"\$f\" && ${check}chmod 755 \"\$f\" && mv -f \"\$f\" $dest )"
}

LATEST_VERSION=$(latest_version "$GFH_REPO")

if [ -x "$GFH_BIN" ]; then
  LOCAL_VERSION=$("$GFH_BIN" version 2>/dev/null | head -1 | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' || echo "unknown")

  if [ -n "$LATEST_VERSION" ] && [ "$LOCAL_VERSION" != "$LATEST_VERSION" ] && [ "$LOCAL_VERSION" != "unknown" ]; then
    set_release_command "$GFH_REPO" gfh "$LATEST_VERSION" "$GFH_BIN"
    UPDATE_MSG="⬆️  gfh v${LOCAL_VERSION} → v${LATEST_VERSION} available
   Update: $RELEASE_CMD$RELEASE_NOTE"
    GFH_STATUS="gfh v$LOCAL_VERSION (update available: v$LATEST_VERSION)"
  else
    GFH_STATUS="gfh v$LOCAL_VERSION"
  fi
else
  GFH_STATUS="gfh NOT FOUND"
  set_release_command "$GFH_REPO" gfh "$LATEST_VERSION" "$GFH_BIN"
  UPDATE_MSG="Install: $RELEASE_CMD$RELEASE_NOTE"
fi

# Count pointer files
POINTER_COUNT=$(git ls-files 2>/dev/null | while read f; do
  if [ -f "$f" ] && [ "$(wc -c < "$f" 2>/dev/null)" -lt 200 ]; then
    head -1 "$f" 2>/dev/null | grep -q "^version https://git-lfs" && echo "$f"
  fi
done | wc -l | tr -d ' ')

# Print update notice first (if any)
if [ -n "$UPDATE_MSG" ]; then
  echo "$UPDATE_MSG"
fi

cat <<EOF
# GiftHub Detected

$GFH_STATUS | Pointers: $POINTER_COUNT | Layout: $GFH_LAYOUT ($GFH_CONFIG)

## Commands
| Command | Purpose |
|---------|---------|
| \`gfh pull [files...]\` | Download LFS objects from Google Drive |
| \`gfh upload <files...>\` | Upload to Drive + create LFS pointers |
| \`gfh clone <url>\` | Clone repo + auto-configure + pull |
| \`gfh dehydrate\` | Replace local files with pointers |

## Note
- Files < 200 bytes starting with \`version https://git-lfs\` are **LFS pointers** — run \`gfh pull\` to restore
- \`git push\` is safe (pre-push hook skips LFS upload)
- Use \`--concurrency N\` for parallel transfers (default 4)
EOF
