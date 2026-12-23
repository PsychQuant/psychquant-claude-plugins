#!/bin/bash
# Auto-install and update check for che-apple-notes-mcp

BINARY_NAME="CheAppleNotesMCP"
INSTALL_PATH="$HOME/bin/$BINARY_NAME"
GITHUB_REPO="PsychQuant/che-apple-notes-mcp"

LOCATIONS=(
    "$HOME/bin/$BINARY_NAME"
    "/usr/local/bin/$BINARY_NAME"
    "$HOME/.local/bin/$BINARY_NAME"
)

MCP_FOUND=false
MCP_PATH=""

for loc in "${LOCATIONS[@]}"; do
    if [[ -x "$loc" ]]; then
        MCP_FOUND=true
        MCP_PATH="$loc"
        break
    fi
done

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

if [[ "$MCP_FOUND" == "true" ]]; then
    INSTALLED_VERSION=$(timeout 2 "$MCP_PATH" --version 2>/dev/null | awk '{print $NF}' || true)
    LATEST_VERSION=$(latest_version "$GITHUB_REPO")

    if [[ -n "$INSTALLED_VERSION" && -n "$LATEST_VERSION" ]]; then
        if [[ "$INSTALLED_VERSION" != "$LATEST_VERSION" ]]; then
            echo "⬆️  che-apple-notes-mcp v$INSTALLED_VERSION → v$LATEST_VERSION available"
            set_release_command "$GITHUB_REPO" "$BINARY_NAME" "$LATEST_VERSION" "$MCP_PATH"
            echo "   Update: $RELEASE_CMD$RELEASE_NOTE"
        else
            echo "✓ che-apple-notes-mcp v$INSTALLED_VERSION (latest)"
        fi
    elif [[ -n "$INSTALLED_VERSION" ]]; then
        echo "✓ che-apple-notes-mcp v$INSTALLED_VERSION installed"
    else
        echo "✓ che-apple-notes-mcp installed: $MCP_PATH"
    fi
else
    echo "⚠️  che-apple-notes-mcp not found — install on first MCP call, or run:"
    set_release_command "$GITHUB_REPO" "$BINARY_NAME" "$(latest_version "$GITHUB_REPO")" "$INSTALL_PATH"
    echo "   $RELEASE_CMD$RELEASE_NOTE"
fi
