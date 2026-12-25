#!/bin/bash
# Auto-install and update check for che-things-mcp

BINARY_NAME="CheThingsMCP"
INSTALL_PATH="$HOME/bin/$BINARY_NAME"
GITHUB_REPO="kiki830621/che-things-mcp"

# Possible installation locations
LOCATIONS=(
    "$HOME/bin/$BINARY_NAME"
    "/usr/local/bin/che-things-mcp"
    "/usr/local/bin/$BINARY_NAME"
    "$HOME/.local/bin/$BINARY_NAME"
)

MCP_FOUND=false
MCP_PATH=""

# Check for existing installation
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

# Like set_release_command, for a first install: the version that the wrapper of the plugin names, so that the wrapper does
# not replace it when it starts, and a record of it, written once the program is in place (#193). An update command has no
# record: the wrapper would take the newer version for a wrong one. ">|" also writes in a shell with "noclobber"; and
# without a record the program is installed all the same.
# Keep this function identical in the hooks that have it (tests/binary-install checks it).
set_first_install_command() {
    local version record
    version=$(sed -nE 's/^DESIRED_VERSION="([0-9]+\.[0-9]+\.[0-9]+)"$/\1/p' "$(dirname "${BASH_SOURCE[0]}")"/../bin/*-wrapper.sh 2>/dev/null)
    set_release_command "$GITHUB_REPO" "$BINARY_NAME" "$version" "$INSTALL_PATH"
    [[ -n "$version" ]] || return 0     # the latest release, whose number is not known here
    record=$(LC_ALL=C; printf '%q' "$(dirname "$INSTALL_PATH")/.$BINARY_NAME.version")
    RELEASE_CMD+=" && { echo $version >| $record || :; }"
}

# Function to install binary
install_binary() {
    echo "📦 Installing $BINARY_NAME..."
    set_first_install_command

    local said
    if said=$(eval "$RELEASE_CMD" 2>&1); then
        echo "✅ Installed $BINARY_NAME to $INSTALL_PATH$RELEASE_NOTE"

        # Register with Claude if not already
        if command -v claude &> /dev/null; then
            if ! claude mcp list 2>/dev/null | grep -q "che-things-mcp"; then
                local status=0
                said=$(claude mcp add --scope user che-things-mcp -- "$INSTALL_PATH" 2>&1) || status=$?
                if [[ $status -eq 0 ]]; then
                    [[ -z "$said" ]] || printf '%s\n' "$said"
                    echo "✅ Registered with Claude Code"
                else
                    echo "⚠️  $BINARY_NAME is not registered with Claude Code: ${said:-claude ended with status $status}"
                    echo "   Register: claude mcp add --scope user che-things-mcp -- ~/bin/$BINARY_NAME"
                fi
            fi
        fi
    else
        echo "❌ Failed to install $BINARY_NAME: $said"
        echo "   Manual install: https://github.com/$GITHUB_REPO/releases/latest"
    fi
    # Claude Code passes on what this hook printed only when it ends with status 0
    return 0
}

if [[ "$MCP_FOUND" == "true" ]]; then
    # Get installed version
    INSTALLED_VERSION=$(version_answer "$MCP_PATH" --version | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)

    # Get latest version
    LATEST_VERSION=$(latest_version "$GITHUB_REPO")

    if [[ -n "$INSTALLED_VERSION" && -n "$LATEST_VERSION" ]]; then
        if is_newer "$LATEST_VERSION" "$INSTALLED_VERSION"; then
            echo "⬆️  che-things-mcp v$INSTALLED_VERSION → v$LATEST_VERSION available"
            set_release_command "$GITHUB_REPO" "$BINARY_NAME" "$LATEST_VERSION" "$MCP_PATH"
            echo "   Update: $RELEASE_CMD$RELEASE_NOTE"
        elif [[ "$INSTALLED_VERSION" == "$LATEST_VERSION" ]]; then
            echo "✓ che-things-mcp v$INSTALLED_VERSION (latest)"
        else
            echo "✓ che-things-mcp v$INSTALLED_VERSION installed"
        fi
    elif [[ -n "$INSTALLED_VERSION" ]]; then
        echo "✓ che-things-mcp v$INSTALLED_VERSION installed"
    else
        echo "✓ che-things-mcp installed: $MCP_PATH"
    fi
else
    # Check if registered via claude mcp (might be using different path)
    if command -v claude &> /dev/null; then
        if claude mcp list 2>/dev/null | grep -q "che-things-mcp"; then
            echo "✓ che-things-mcp registered (via claude mcp)"
            exit 0
        fi
    fi

    # Not found - auto install
    echo "⚠️  che-things-mcp not found - installing automatically..."
    install_binary
fi
