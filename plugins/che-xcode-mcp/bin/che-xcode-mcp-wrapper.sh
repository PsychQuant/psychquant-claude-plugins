#!/bin/bash
# Version-aware auto-download wrapper for CheXcodeMCP.
# Also loads ASC credentials from ~/.appstoreconnect/config
#
# Design:
# - DESIRED_VERSION below names the release of the binary; plugin.json has the version of the plugin
# - Compares against ~/bin/.CheXcodeMCP.version sidecar
# - Re-downloads when the two differ
# - Downloads to a new file, checks its SHA-256 and renames it, so a failed download never breaks things
# - Falls back to releases/latest if that release is missing

set -u

REPO="PsychQuant/che-xcode-mcp"
BINARY_NAME="CheXcodeMCP"
INSTALL_DIR="$HOME/bin"
BINARY="$INSTALL_DIR/$BINARY_NAME"
VERSION_FILE="$INSTALL_DIR/.${BINARY_NAME}.version"

# --- Load credentials ---
CONFIG="$HOME/.appstoreconnect/config"
if [[ -f "$CONFIG" ]]; then
    while IFS='=' read -r key value; do
        [[ "$key" =~ ^#.*$ || -z "$key" ]] && continue
        value="${value#\"}" && value="${value%\"}"
        case "$key" in
            ASC_KEY_ID)           [[ -z "${ASC_KEY_ID:-}" ]]           && export ASC_KEY_ID="$value" ;;
            ASC_ISSUER_ID)        [[ -z "${ASC_ISSUER_ID:-}" ]]        && export ASC_ISSUER_ID="$value" ;;
            ASC_PRIVATE_KEY_PATH) [[ -z "${ASC_PRIVATE_KEY_PATH:-}" ]]  && export ASC_PRIVATE_KEY_PATH="$value" ;;
        esac
    done < "$CONFIG"
fi

if [[ -z "${ASC_KEY_ID:-}" || -z "${ASC_ISSUER_ID:-}" || -z "${ASC_PRIVATE_KEY_PATH:-}" ]]; then
    echo "ERROR: ASC credentials not configured!" >&2
    echo "" >&2
    echo "Create ~/.appstoreconnect/config with:" >&2
    echo "  ASC_KEY_ID=YOUR_KEY_ID" >&2
    echo "  ASC_ISSUER_ID=YOUR_ISSUER_ID" >&2
    echo "  ASC_PRIVATE_KEY_PATH=~/.appstoreconnect/private_keys/AuthKey_XXXX.p8" >&2
    echo "" >&2
    echo "Get your API key from: https://appstoreconnect.apple.com/access/integrations/api" >&2
    exit 1
fi

ASC_PRIVATE_KEY_PATH="${ASC_PRIVATE_KEY_PATH/#\~/$HOME}"
export ASC_PRIVATE_KEY_PATH

# --- Version-aware binary management ---

# Locate plugin root via wrapper's own path (more reliable than $CLAUDE_PLUGIN_ROOT
# which isn't guaranteed in MCP spawn env). Wrapper lives at PLUGIN_ROOT/bin/*.sh.
PLUGIN_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# The release of the binary to install. The plugin has a version number of its own (#176).
DESIRED_VERSION="0.5.0"

# 0.5.0 and later need macOS 15; 0.3.0 is the last version for older systems.
OS_MAJOR=$(sw_vers -productVersion 2>/dev/null | cut -d. -f1)
if [[ "$OS_MAJOR" =~ ^[0-9]+$ ]] && (( OS_MAJOR < 15 )); then DESIRED_VERSION="0.3.0"; fi

# Read currently installed version from sidecar (empty string if file missing/unreadable).
INSTALLED_VERSION=""
[[ -f "$VERSION_FILE" ]] && INSTALLED_VERSION=$(tr -d '[:space:]' < "$VERSION_FILE" 2>/dev/null || true)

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

# Decide whether to download.
NEED_DOWNLOAD=false
REASON=""
if [[ ! -x "$BINARY" ]]; then
    NEED_DOWNLOAD=true
    REASON="binary not installed"
elif [[ -n "$DESIRED_VERSION" ]] && [[ "$INSTALLED_VERSION" != "$DESIRED_VERSION" ]]; then
    # Claude Code marks the directory of a plugin version that an update or a rollback has replaced. A session from
    # before keeps running this wrapper from there: the binary belongs to the version that is installed now (#181).
    if [[ -e "$PLUGIN_ROOT/.orphaned_at" ]]; then
        echo "$BINARY_NAME: this session runs a copy of the plugin that is no longer the installed one — starting the binary as it is (v${INSTALLED_VERSION:-unknown}, this session's plugin wants v$DESIRED_VERSION)" >&2
    else
        NEED_DOWNLOAD=true
        REASON="plugin wants v${DESIRED_VERSION}, installed is v${INSTALLED_VERSION:-unknown}"
    fi
fi

if $NEED_DOWNLOAD; then
    echo "$BINARY_NAME: $REASON — downloading from $REPO..." >&2
    mkdir -p "$INSTALL_DIR"
    if install_release "$REPO" "$BINARY_NAME" "$BINARY" "$DESIRED_VERSION"; then
        echo "${DESIRED_VERSION:-unknown}" > "$VERSION_FILE"
        echo "$BINARY_NAME: installed $INSTALLED_FROM" >&2
    elif [[ -x "$BINARY" ]]; then
        echo "$BINARY_NAME: WARNING — $INSTALL_ERROR. Keeping the existing binary" >&2
    else
        echo "$BINARY_NAME: ERROR — $INSTALL_ERROR" >&2
        echo "  Install manually: https://github.com/$REPO/releases" >&2
        exit 1
    fi
fi

exec "$BINARY" "$@"
