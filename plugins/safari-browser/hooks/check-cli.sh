#!/bin/bash
# Check if safari-browser CLI is installed, whether it is older than its source, and whether there is a newer release.
#
# Two questions, because neither answers the other. Fixes land on main long before a release is cut, so for someone
# with a source checkout the checkout is the yardstick. Most users have no checkout; for them it is the latest release,
# which the hook asks GitHub for once a day at most (#155). The hook only prints: it never installs or replaces anything.
#
# A binary built since safari-browser#278 can say what it is: `--version` prints
# `git describe` of the commit it was built from. When that commit is in the history of
# the checkout's HEAD, the hook counts the commits since it that touch what the compiler
# reads, so a docs-only commit never makes the CLI "outdated".
#
# When the commit cannot be placed in that history, the hook says why and falls back to
# the file-time signal it always used: the build time of ~/bin/safari-browser against the
# last commit that touched the compiled code. That case is common, not exotic: this
# repository squash-merges, so a binary built from a PR branch can never become an
# ancestor of main, and stopping at "cannot compare" would mean never warning again.
# Binaries from before #278 (they reject `--version`) and builds without git (`unknown`)
# use the file-time signal directly.

BINARY_NAME="safari-browser"
INSTALL_PATH="$HOME/bin/$BINARY_NAME"
# Where the source checkout is. A settings file does not expand a leading ~ (#167). Any other relative path gets a dot
# in front, so that ls and git do not take it for an option, and a shell does not expand ~name, or =name in zsh (#205).
SOURCE_DIR="${SAFARI_BROWSER_SOURCE_DIR:-$HOME/Developer/safari-browser}"
[[ "$SOURCE_DIR" == "~" || "$SOURCE_DIR" == "~/"* ]] && SOURCE_DIR="$HOME${SOURCE_DIR#"~"}"
[[ "$SOURCE_DIR" == [/.]* ]] || SOURCE_DIR="./$SOURCE_DIR"
COMPILED_PATHS=(Sources Package.swift Package.resolved)

# The version probe's temp file and process group, cleaned up however the probe ends.
# read_version runs inside $(...), a subshell that inherits neither these variables'
# later values nor the traps, so it installs this cleanup itself.
PROBE_OUT=""
PROBE_PID=""
probe_cleanup() {
    [[ -n "$PROBE_PID" ]] && kill -KILL -- "-$PROBE_PID" 2>/dev/null
    [[ -n "$PROBE_OUT" ]] && rm -f "$PROBE_OUT"
    PROBE_PID=""
    PROBE_OUT=""
}

# The latest release that GitHub named last, and as the file's time the last time the hook asked, answer or not.
RELEASE_CACHE="$HOME/.cache/safari-browser/latest-release"
MANUAL_INSTALL="https://github.com/PsychQuant/safari-browser#install-a-release-binary-280"
CHANGELOG="https://github.com/PsychQuant/safari-browser/blob/main/CHANGELOG.md"

print_install_hint() {
    echo "   Then, in ${1:-$SOURCE_DIR}:"
    echo "     make install                                  # ad-hoc signed"
    echo "     DEVELOPER_ID=<cert-sha1> make install-signed   # Developer ID signed"
    echo "   Use install-signed if you want history / bookmarks / cloud-tabs /"
    echo "   downloads: those need Full Disk Access, and an ad-hoc grant stops"
    echo "   applying after every rebuild (safari-browser#119)."
}

# First line of `--version`, within about 4 seconds in the worst case (measured 3.9).
# This runs at every session start, so a binary that hangs must cost a few seconds and not
# the session. The probe gets a process group of its own (job control), so its children
# are stopped with it; TERM first, then KILL after half a second, because a child that
# ignores TERM would otherwise be waited for until it chose to exit. The group also
# carries its own 4-second deadline (a timer that KILLs the group), because having a group
# of its own means a SIGKILL sent to the hook's group no longer reaches it: if the hook is
# killed outright, nothing else would stop a hung probe. Prints nothing when the flag is
# rejected (a build from before #278), the binary fails, or it is too slow. Only the first
# 4 KiB are read: the answer is one short line, and the caller rejects anything longer.
# Call it with stderr discarded: bash reports a job it had to kill on stderr.
read_version() {
    local waited=0 grace=0
    trap probe_cleanup EXIT
    trap 'exit 1' INT TERM HUP
    PROBE_OUT=$(mktemp "${TMPDIR:-/tmp}/check-cli.XXXXXX") || return 1
    set -m
    /bin/sh -c '(sleep 4; kill -KILL 0) & exec "$0" --version' "$INSTALL_PATH" \
        >"$PROBE_OUT" 2>/dev/null </dev/null &
    PROBE_PID=$!
    set +m
    while kill -0 "$PROBE_PID" 2>/dev/null; do
        if (( waited >= 30 )); then
            kill -TERM -- "-$PROBE_PID" 2>/dev/null
            while kill -0 "$PROBE_PID" 2>/dev/null && (( grace < 5 )); do
                sleep 0.1
                grace=$((grace + 1))
            done
            kill -KILL -- "-$PROBE_PID" 2>/dev/null
            wait "$PROBE_PID" 2>/dev/null
            probe_cleanup
            return 1
        fi
        sleep 0.1
        waited=$((waited + 1))
    done
    if wait "$PROBE_PID"; then
        head -c 4096 "$PROBE_OUT" | head -n 1
    fi
    # The probe exited; anything it left running in its group goes with it.
    probe_cleanup
}

# Compare the commit the binary was built from with the checkout. Returns 1 (and says
# why) when the commit cannot be placed in the history of HEAD, so the caller can fall
# back to file times.
report_by_commit() {
    local commit count latest noun
    commit=$(git -C "$SOURCE_DIR" rev-parse --verify --quiet "$BUILD_REF^{commit}" 2>/dev/null) || {
        echo "ℹ️  $BINARY_NAME was built from $BUILD_REF, which is not in $SOURCE_DIR (built elsewhere, the checkout is behind, or the commit was squashed or rebased away): comparing file times instead."
        return 1
    }
    if ! git -C "$SOURCE_DIR" merge-base --is-ancestor "$commit" HEAD 2>/dev/null; then
        # The usual case: the binary was built from a PR branch that was then squash-merged
        # (or rebased) with the same code. Same compiled code as HEAD means nothing is newer.
        if git -C "$SOURCE_DIR" diff --quiet "$commit" HEAD -- "${COMPILED_PATHS[@]}" 2>/dev/null; then
            return 0
        fi
        if git -C "$SOURCE_DIR" merge-base --is-ancestor HEAD "$commit" 2>/dev/null; then
            echo "ℹ️  $BINARY_NAME was built from $BUILD_REF, which is newer than $SOURCE_DIR's HEAD (the checkout is behind): comparing file times instead."
        else
            echo "ℹ️  $BINARY_NAME was built from $BUILD_REF, which is not in the history of $SOURCE_DIR's HEAD (another branch, or a commit that was squash-merged, rebased or amended): comparing file times instead."
        fi
        return 1
    fi
    count=$(git -C "$SOURCE_DIR" rev-list --count "$commit..HEAD" -- "${COMPILED_PATHS[@]}" 2>/dev/null)
    [[ "$count" =~ ^[0-9]+$ ]] || return 0
    if (( count > 0 )); then
        noun="commit"
        (( count > 1 )) && noun="commits"
        latest=$(git -C "$SOURCE_DIR" log -1 --format='%h %s' -- "${COMPILED_PATHS[@]}" 2>/dev/null)
        echo "⬆️  $BINARY_NAME is behind its source: $count $noun touching the compiled code since this build ($VERSION)"
        echo "   Latest code change: $latest"
        if [[ "$VERSION" == *-dirty ]]; then
            echo "   The build had uncommitted changes, so some of these may already be in it."
        else
            echo "   Fixes merged since the build are not in the installed binary."
        fi
        print_install_hint
    fi
    return 0
}

# The signal for binaries that cannot say what they are, or whose commit cannot be placed.
report_by_file_times() {
    local src_line src_ts bin_ts bin_date src_date
    # Last commit touching what the compiler reads (not docs/openspec/tests).
    src_line=$(git -C "$SOURCE_DIR" log -1 --format='%ct %h %s' -- "${COMPILED_PATHS[@]}" 2>/dev/null)
    src_ts="${src_line%% *}"
    # Not from PATH: GNU coreutils has another -f and another -r (#208)
    bin_ts=$(/usr/bin/stat -f %m "$INSTALL_PATH" 2>/dev/null)

    if [[ "$src_ts" =~ ^[0-9]+$ && "$bin_ts" =~ ^[0-9]+$ && "$src_ts" -gt "$bin_ts" ]]; then
        bin_date=$(/bin/date -r "$bin_ts" '+%Y-%m-%d %H:%M')
        src_date=$(/bin/date -r "$src_ts" '+%Y-%m-%d %H:%M')
        echo "⬆️  $BINARY_NAME binary is older than its source (binary $bin_date, source $src_date)"
        echo "   Last code change: ${src_line#* }"
        echo "   Fixes merged since the build are not in the installed binary."
        print_install_hint
    fi
}

# Prints the version of the latest release, or nothing. Not api.github.com: its limit for callers without a login is
# shared by everyone behind one address (#170). The time is noted before the question, so without a network one session
# start a day waits for it and not all of them; and when it cannot be noted, the hook does not ask.
latest_release() {
    local now asked answer
    now=$(date +%s)
    asked=$(/usr/bin/stat -f %m "$RELEASE_CACHE" 2>/dev/null) || asked=0      # the stat of GNU coreutils has another -f
    if (( now - asked >= 86400 || asked > now )); then
        mkdir -p "${RELEASE_CACHE%/*}" && touch "$RELEASE_CACHE" || return
        # -L: a renamed or transferred repository answers with its new name first, and only then with the tag
        answer=$(curl -sIL --max-time 3 "https://github.com/PsychQuant/safari-browser/releases/latest" |
            sed -nE 's|^[Ll]ocation: https://github\.com/[^/]+/[^/]+/releases/tag/v([0-9]+\.[0-9]+\.[0-9]+)[[:space:]]*$|\1|p' | tail -1)
        [[ -z "$answer" ]] || echo "$answer" >"$RELEASE_CACHE"
    fi
    grep -m 1 -xE '[0-9]{1,9}(\.[0-9]{1,9}){2}' "$RELEASE_CACHE"
} 2>/dev/null

# Succeeds when version $1 is newer than version $2. For some minutes after a release, releases/latest can still name
# the one before it (#180).
is_newer() {
    [[ "$1" != "$2" && "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" == "$1" ]]
}

# One line when there is a newer release than the installed program, and a second one when its first number is another.
# Only a version that starts with a release number can be compared: v2.9.0, or v2.9.0-35-g5951ff4 for a build
# made after that release.
report_newer_release() {
    local installed latest how="install it by hand: $MANUAL_INSTALL"
    [[ "$VERSION" =~ ^v?([0-9]+\.[0-9]+\.[0-9]+)(-[0-9]+-g[0-9a-f]+)?(-dirty)?$ ]] || return
    installed="${BASH_REMATCH[1]}"
    latest=$(latest_release)
    [[ -n "$latest" ]] && is_newer "$latest" "$installed" || return
    # self-update came with v2.8.0, and it replaces only a program with the Developer ID signature that the releases have
    if ! is_newer 2.8.0 "$installed" &&
        codesign -dvv "$INSTALL_PATH" 2>&1 | grep -q '^Authority=Developer ID Application: .*(6W377FS7BS)$'; then
        how="run: $BINARY_NAME self-update"
    fi
    echo "⬆️  $BINARY_NAME v$latest available (installed $VERSION) — $how"
    [[ "${latest%%.*}" == "${installed%%.*}" ]] ||
        echo "   The first number of the version differs, so scripts that use it can need changes: $CHANGELOG"
}

# git clones only into an empty directory, or into a place that it can make: the nearest thing that exists above it is
# a directory to write in. When the hook cannot find out, the answer is no (#203), and WHY_NOT says why.
WHY_NOT=""
can_clone_into() {
    local place="$1" inside detour=""
    WHY_NOT="something else is in that place, or it cannot be read or written"
    if [[ -d "$place" ]]; then
        inside=$(ls -A "$place" 2>/dev/null) || return 1
        [[ -z "$inside" ]] || return 1
    fi
    while [[ ! -e "$place" && ! -L "$place" ]]; do
        [[ "${place##*/}" != . && "${place##*/}" != .. ]] || detour=yes
        [[ "$place" == */* ]] || { place=.; break; }
        place="${place%/*}"
        place="${place:-/}"
    done
    [[ -d "$place" && -w "$place" && -x "$place" ]] || return 1
    # git refuses new/.. and new/. because it makes new first and then finds them in its way. It can clone into the
    # others, but new/../browser leaves an empty new behind: the hook asks for a place without the detour (#205, #212).
    [[ -n "$detour" ]] || return 0
    WHY_NOT="the path has . or .. after a directory that does not exist"
    return 1
}

if [[ ! -x "$INSTALL_PATH" ]]; then
    echo "⚠️  $BINARY_NAME not found at $INSTALL_PATH"
    if [[ -e "$SOURCE_DIR/.git" ]]; then
        print_install_hint
    elif can_clone_into "$SOURCE_DIR"; then
        echo "   Clone first:"
        # Quoted for a shell, in the C locale because bash 3.2 breaks characters such as 王 in a UTF-8 one
        echo "     git clone git@github.com:PsychQuant/safari-browser.git $(LC_ALL=C; printf '%q' "$SOURCE_DIR")"
        print_install_hint
    else
        echo "   Found no checkout in $SOURCE_DIR, and this is no place to clone into: $WHY_NOT."
        echo "   Choose another or an empty directory, set SAFARI_BROWSER_SOURCE_DIR to it, and clone:"
        echo "     git clone git@github.com:PsychQuant/safari-browser.git <directory>"
        print_install_hint "that directory"
    fi
    exit 0
fi

# Plain text only, and short: the string is shown, and part of it becomes a git argument.
VERSION=$(read_version 2>/dev/null)
(( ${#VERSION} <= 128 )) || VERSION=""
[[ "$VERSION" =~ ^[A-Za-z0-9][A-Za-z0-9._+-]*$ ]] || VERSION=""

echo "✓ $BINARY_NAME installed: $INSTALL_PATH${VERSION:+ ($VERSION)}"

# Freshness: only when the source checkout is there. In a linked worktree .git is a file. Without a checkout → stay
# silent, unless the user said where it is.
if [[ -e "$SOURCE_DIR/.git" ]]; then
    # What the binary was built from: a bare hash (no tag reachable at build time), or
    # `git describe` output. git resolves `<tag>-<n>-g<hash>` by the hash alone (the tag
    # name and the count are not consulted, so a tag the checkout lacks does not matter);
    # a plain `<tag>` (a build exactly on it) resolves only if the checkout has that tag.
    # `-dirty` only says the tree had edits; it names no other commit.
    BUILD_REF=""
    if [[ "$VERSION" =~ ^([0-9a-f]{7,40})(-dirty)?$ ]]; then
        BUILD_REF="${BASH_REMATCH[1]}"
    elif [[ "$VERSION" =~ ^v[0-9] ]]; then
        BUILD_REF="${VERSION%-dirty}"
    fi

    if [[ -z "$BUILD_REF" ]] || ! report_by_commit; then
        report_by_file_times
    fi
elif [[ -n "$SAFARI_BROWSER_SOURCE_DIR" ]]; then
    echo "ℹ️  SAFARI_BROWSER_SOURCE_DIR is $SOURCE_DIR, but there is no checkout: did not compare $BINARY_NAME with its source."
fi

report_newer_release

exit 0
