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
        sed -nE 's|^[Ll]ocation: https://github\.com/[^/]+/[^/]+/releases/tag/v([0-9]+\.[0-9]+\.[0-9]+)[[:space:]]*$|\1|p' | tail -1
}

# Succeeds when version $1 is newer than version $2. For some minutes after a release, releases/latest can still name
# the one before it (#180).
is_newer() {
    [[ "$1" != "$2" && "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" == "$1" ]]
}

# Prints what the program and arguments "$@" answer, and ends the program and its child processes after 2 seconds. macOS has
# a `timeout` of its own only since version 27 (#187). Without it perl leads a process group of its own, starts the program
# in it and waits; its handler replaces an ignored alarm, and ends the whole group (#194). SIGKILL in both cases, because a
# program can ignore SIGTERM; "timeout -k" leaves out the child processes of a program that has ended (#196).
# Keep this function identical in all hooks (tests/binary-install checks it).
version_answer() {
    if command -v timeout >/dev/null; then
        timeout -s KILL 2 "$@"
    else
        perl -e 'setpgrp; my $pid = fork // exit 1; exec @ARGV or exit 1 unless $pid;
            $SIG{ALRM} = sub { kill KILL => -$$ }; alarm 2; wait' "$@"
    fi 2>/dev/null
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
        # Not api.github.com: its limit for callers without a login is shared by everyone behind one address (#170).
        # No -f: curl refuses it when ~/.curlrc has "fail-with-body" (#175)
        sum=$(curl -sL --max-time 5 "$url.sha256" 2>/dev/null | grep -oE '^[0-9a-f]{64}' | head -1)
        [[ -n "$sum" ]] || sum=$(curl -sL --max-time 5 "https://github.com/$1/releases/expanded_assets/v$3" 2>/dev/null |
            awk -v asset="/releases/download/v$3/$2\"" '
                index($0, "/releases/download/") { found = index($0, asset) }
                found && match($0, /sha256:[0-9a-f]+/) { print substr($0, RSTART + 7, RLENGTH - 7); exit }' |
            grep -xE '[0-9a-f]{64}')
    fi
    RELEASE_NOTE=""
    if [[ -n "$sum" ]]; then
        check="shasum -a 256 -c - <<< \"$sum  \$f\" && "
    else
        # A network can answer every request with a page of its own, which hides the checksum as well (#179)
        check="{ od -An -tx1 -N4 \"\$f\" | command grep -qE '^ *(ca +fe +ba +be|cf +fa +ed +fe|23 +21)' || { echo 'the download is not a program' >&2; false; }; } && "
        RELEASE_NOTE=$'\n   The download is not checked: its published SHA-256 could not be read.'
    fi
    # ~/.curlrc stays in use, because it can hold a proxy (#175). Its "no-clobber" would write beside an existing file, so
    # the new file is removed first; and the status is compared here, because -f does not go with its "fail-with-body".
    # The status is a line of its own, because settings such as "dump-header" write before or after it, or even send the
    # errors of curl there. "command" passes by an alias such as rm=trash of the shell the user pastes this into.
    # zsh does not run the EXIT trap of a subshell that a signal ends, so the signals are named too
    RELEASE_CMD="mkdir -p $dir && ( f=\$(mktemp $dest.XXXXXX) && trap 'command rm -f \"\$f\"' EXIT HUP INT TERM && command rm -f \"\$f\" && { s=\$(curl -sSL -w 'HTTP %{http_code}\n' -o \"\$f\" $url) && command grep -qx 'HTTP 200' <<< \"\$s\" || { echo \"the download failed: \$s\" >&2; false; }; } && ${check}chmod 755 \"\$f\" && mv -f \"\$f\" $dest )"
}

LATEST_VERSION=$(latest_version "$GFH_REPO")

if [ -x "$GFH_BIN" ]; then
  LOCAL_VERSION=$(version_answer "$GFH_BIN" version </dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)

  if [ -z "$LOCAL_VERSION" ]; then
    # For example macOS ends it at once, because an older command wrote into the file while a gfh was running (#173)
    GFH_STATUS="gfh installed, but it does not report a version"
    set_release_command "$GFH_REPO" gfh "$LATEST_VERSION" "$GFH_BIN"
    UPDATE_MSG="⚠️  \`gfh version\` does not report a version, so gfh may be broken. This installs the latest one:
   Install: $RELEASE_CMD$RELEASE_NOTE"
  elif [ -n "$LATEST_VERSION" ] && is_newer "$LATEST_VERSION" "$LOCAL_VERSION"; then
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
