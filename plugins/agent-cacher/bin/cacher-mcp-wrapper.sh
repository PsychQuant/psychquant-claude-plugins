#!/bin/bash
# cacher-mcp-wrapper.sh — installs the `cacher` command and the `cacher-mcp` server of PsychQuant/agent-cacher from
# their GitHub release when they are missing or stale, then starts the server.
#
# - DESIRED_VERSION names the release of the two programs; plugin.json has the version of the plugin.
# - ~/bin/.cacher.version and ~/bin/.cacher-mcp.version record what was installed.
# - A copy found elsewhere, such as a source build, is NEVER auto-replaced.

GITHUB_REPO="PsychQuant/agent-cacher"
INSTALL_DIR="$HOME/bin"
DESIRED_VERSION="0.1.0"
PLUGIN_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# --- Install from a GitHub release ---
# Plugins are installed one by one and cannot share a file: keep the functions down to the end marker identical in all
# wrappers (tests/binary-install checks it). They do not use api.github.com: its limit for callers without a login, 60
# requests an hour, is shared by everyone behind one address (#170).

# Prints the version of the latest release of repository $1, or nothing.
latest_version() {
    # -L: a renamed or transferred repository answers with its new name first, and only then with the tag
    curl -sIL --max-time 10 "https://github.com/$1/releases/latest" 2>/dev/null |
        sed -nE 's|^[Ll]ocation: https://github\.com/[^/]+/[^/]+/releases/tag/v([0-9]+\.[0-9]+\.[0-9]+)[[:space:]]*$|\1|p' | tail -1
}

# Prints the SHA-256 published for asset $2 of release v$3 of repository $1, or nothing.
published_sha256() {
    local base="https://github.com/$1/releases" sum
    sum=$(curl -sL --max-time 10 "$base/download/v$3/$2.sha256" 2>/dev/null | grep -oE '^[0-9a-f]{64}' | head -1)
    [[ -n "$sum" ]] || sum=$(curl -sL --max-time 10 "$base/expanded_assets/v$3" 2>/dev/null |
        awk -v asset="/releases/download/v$3/$2\"" '
            index($0, "/releases/download/") { found = index($0, asset) }
            found && match($0, /sha256:[0-9a-f]+/) { print substr($0, RSTART + 7, RLENGTH - 7); exit }' |
        grep -xE '[0-9a-f]{64}')
    echo "$sum"
}

# Downloads $1 to $2. Otherwise it sets INSTALL_ERROR and returns 2 when the server has no such file, else 1.
download() {
    local out status
    # ~/.curlrc stays in use, because it can hold a proxy. Its "no-clobber" would write beside an existing file, its
    # "remote-time" would make the file look old, and with its "fail" or "fail-with-body" curl ends with 22 after a 404,
    # but prints the status all the same.
    rm -f "$2"
    out=$(curl -sSL --no-remote-time --connect-timeout 10 --max-time 300 -w '\n%{http_code}' -o "$2" "$1" 2>&1)
    status=$?
    if [[ $status -ne 0 && $status -ne 22 ]]; then
        status=$(sed -n '/^curl: (/{p;q;}' <<< "$out")      # "verbose" prints other lines before the error
        INSTALL_ERROR="the download failed: ${status:-${out%%$'\n'*}}"
        return 1
    fi
    status="${out##*$'\n'}"
    case "$status" in
        200) return 0 ;;
        404) INSTALL_ERROR="the release has no such file (HTTP 404): $1"; return 2 ;;
        403|429) INSTALL_ERROR="GitHub refused the request (HTTP $status), as it does after too many requests from one network; try again later" ;;
        *) INSTALL_ERROR="GitHub answered HTTP $status for $1" ;;
    esac
    return 1
}

# Succeeds when file $1 begins like a program: a Mach-O file, for several processors or for one, or a script.
is_program() {
    case "$(od -An -tx1 -N4 "$1" 2>/dev/null | tr -d '[:space:]')" in
        cafebabe|cffaedfe|2321*) return 0 ;;
    esac
    return 1
}

# Installs asset $2 of repository $1 at $3, from release v$4 or, when v$4 does not have the file, from the latest one.
# $3 is replaced by a rename, only once the new file is complete and checked: writing into it would make macOS kill
# every server started from it while an older one runs (#171).
# Sets INSTALLED_FROM. On failure it returns 1, INSTALL_ERROR says why, and $3 is as it was.
install_release() {
    local base="https://github.com/$1/releases" version="$4" url tmp result=2 sum got
    INSTALLED_FROM="" INSTALL_ERROR=""
    # left behind by a wrapper that was killed during a download; the slash makes find enter a symbolic link
    find "$(dirname "$3")/" -maxdepth 1 -name "$2.download.*" -mmin +60 -delete 2>/dev/null
    if ! tmp=$(mktemp "$3.download.XXXXXX" 2>&1); then
        INSTALL_ERROR="$tmp"
        return 1
    fi
    if [[ -n "$version" ]]; then
        download "$base/download/v$version/$2" "$tmp"; result=$?
        INSTALLED_FROM="v$version"
    fi
    if [[ $result -eq 2 ]]; then
        version=$(latest_version "$1")
        url="$base/latest/download/$2"
        [[ -z "$version" ]] || url="$base/download/v$version/$2"
        download "$url" "$tmp"; result=$?
        INSTALLED_FROM="the latest release${version:+, v$version}${4:+ (v$4 does not have the file)}"
    fi
    # A network that answers every request with a page of its own hides the checksum as well (#179)
    if [[ $result -eq 0 ]] && ! is_program "$tmp"; then
        INSTALL_ERROR="the download is not a program: the login or filter page of a network can come in its place"
        result=1
    fi
    if [[ $result -eq 0 ]]; then
        sum=""
        [[ -z "$version" ]] || sum=$(published_sha256 "$1" "$2" "$version")
        if [[ -z "$sum" ]]; then
            INSTALLED_FROM="$INSTALLED_FROM, not checked: its published SHA-256 could not be read"
        elif ! got=$(shasum -a 256 2>/dev/null < "$tmp"); then
            INSTALL_ERROR="the SHA-256 of the download could not be computed with shasum"
            result=1
        elif [[ "${got%% *}" != "$sum" ]]; then
            INSTALL_ERROR="the download does not match its published SHA-256 (expected $sum, got ${got%% *})"
            result=1
        fi
    fi
    if [[ $result -eq 0 ]] && ! got=$( { chmod 755 "$tmp" && mv -f "$tmp" "$3"; } 2>&1 ); then
        INSTALL_ERROR="$got"
        result=1
    fi
    [[ $result -eq 0 ]] || { rm -f "$tmp"; return 1; }
}
# --- End of: install from a GitHub release ---

# Installs program $1 when it is missing or stale, and sets FOUND to the copy to start. Fails when there is none.
ensure_binary() {
    local name="$1" installed="$INSTALL_DIR/$1" version_file="$INSTALL_DIR/.$1.version" reason="" version="" loc
    [[ -f "$version_file" ]] && version=$(tr -d '[:space:]' < "$version_file" 2>/dev/null || true)

    # Search order: ~/bin (install target) > /usr/local/bin > ~/.local/bin > source builds
    FOUND=""
    for loc in \
        "$installed" \
        "/usr/local/bin/$name" \
        "$HOME/.local/bin/$name" \
        "$HOME/Developer/agent-cacher/.build/release/$name" \
        "$HOME/Developer/agent-cacher/.build/debug/$name"
    do
        [[ -x "$loc" ]] && { FOUND="$loc"; break; }
    done

    if [[ -z "$FOUND" ]]; then
        reason="binary not installed"
    elif [[ "$FOUND" == "$installed" ]] && [[ "$version" != "$DESIRED_VERSION" ]]; then
        # Claude Code marks the directory of a plugin version that an update or a rollback has replaced. A session from
        # before keeps running this wrapper from there: the binary belongs to the version that is installed now (#181).
        if [[ -e "$PLUGIN_ROOT/.orphaned_at" ]]; then
            echo "$name: this session runs a copy of the plugin that is no longer the installed one — leaving the binary as it is (v${version:-unknown}, this session's plugin wants v$DESIRED_VERSION)" >&2
        else
            reason="plugin wants v${DESIRED_VERSION}, installed is v${version:-unknown}"
        fi
    fi
    [[ -n "$reason" ]] || return 0

    echo "$name: $reason — downloading from $GITHUB_REPO..." >&2
    mkdir -p "$INSTALL_DIR"
    # install_release looks for the leftovers of a killed wrapper under the name of the asset, which is another one here
    find "$INSTALL_DIR/" -maxdepth 1 -name "$name.download.*" -mmin +60 -delete 2>/dev/null
    if install_release "$GITHUB_REPO" "$name-arm64-macos" "$installed" "$DESIRED_VERSION"; then
        echo "$DESIRED_VERSION" > "$version_file"
        echo "$name: installed $INSTALLED_FROM" >&2
    elif [[ -x "$installed" ]]; then
        echo "$name: WARNING — $INSTALL_ERROR. Keeping the existing binary" >&2
    else
        echo "$name: ERROR — $INSTALL_ERROR" >&2
        echo "  Install manually: https://github.com/$GITHUB_REPO/releases" >&2
        return 1
    fi
    FOUND="$installed"
}

# Installs the command `cacher` while the server runs, which does not need it (#188). One session does it at a time: the
# lock is on ~/bin itself, so it leaves no file, and it ends with the processes that hold it. Where the directory cannot
# be locked, the install goes on without the lock.
install_cacher() {
    local tmp=""                                    # the one of install_release, while that runs
    trap 'rm -f "$tmp"; exit 1' HUP TERM
    mkdir -p "$INSTALL_DIR"
    exec 9<"$INSTALL_DIR"
    perl -MFcntl=:flock -e 'open my $dir, "<&=", 9 or exit 2; flock $dir, LOCK_EX | LOCK_NB or exit($!{EWOULDBLOCK} ? 1 : 2)'
    if [[ $? -eq 1 ]]; then
        echo "cacher: another session is checking or installing it" >&2
        return
    fi
    ensure_binary cacher
}

ensure_binary cacher-mcp; status=$?
( install_cacher < /dev/null >&2 & )        # stdout belongs to the server
[[ $status -eq 0 ]] || exit 1

# cacher-mcp reads AGENT_CACHER_DB_PATH for the DB location (see Sources/AgentCacherMCP/CacherMCP.swift).
exec "$FOUND" "$@"
