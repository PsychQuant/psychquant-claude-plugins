#!/bin/bash
# archive-files.sh — copy a directory (or one file) into ./archive/<name>-<timestamp>
#
# Usage: archive-files.sh [target]
#   target   what to back up; defaults to the current directory
#
# What it guarantees:
#   - The copy goes to ./archive/ under the current directory. archived/ is the
#     older name: the hooks still protect it, this script never creates it.
#   - Modification times are kept (cp -p).
#   - When the target is the current directory, its own archive/ and archived/
#     are left out, so a backup holds neither earlier backups nor itself. So is
#     any other top-level entry that is the same directory as ./archive (on a
#     case-insensitive filesystem, the macOS default, ./Archive is ./archive).
#   - Every regular file is compared with its source by SHA-256. A copy that
#     differs is reported and left in place for inspection, never deleted.
#
# Exit status: 0 copied and verified, 1 nothing copied (bad target or usage),
#              2 the copy failed, 3 the copy differs from the source.
#
# Uses only options that BSD (macOS) and GNU tools share, and runs on bash 3.2.

set -u
set -o pipefail

die() { echo "archive-files: $2" >&2; exit "$1"; }

[ "$#" -le 1 ] || die 1 "expected at most one target, got $#"
TARGET="${1:-.}"
# A name starting with - would be read as an option by basename, cp and cd.
case "$TARGET" in -*) TARGET="./$TARGET" ;; esac
[ -e "$TARGET" ] || die 1 "no such file or directory: $TARGET"

if command -v shasum >/dev/null 2>&1; then
    HASH="shasum -a 256"
elif command -v sha256sum >/dev/null 2>&1; then
    HASH="sha256sum"
else
    die 1 "neither shasum nor sha256sum is on PATH; cannot verify the copy"
fi

HERE=$(pwd -P) || die 1 "cannot resolve the current directory"
STAMP=$(date +%Y%m%d-%H%M%S)

# ---- a single file --------------------------------------------------------
if [ ! -d "$TARGET" ]; then
    [ -f "$TARGET" ] || die 1 "not a directory or a regular file: $TARGET"
    DEST="$HERE/archive/$(basename "$TARGET")-$STAMP"
    [ ! -e "$DEST" ] || die 1 "already exists: $DEST"
    mkdir -p "$HERE/archive" || die 2 "cannot create $HERE/archive"
    cp -p "$TARGET" "$DEST" || die 2 "copy failed: $TARGET -> $DEST"
    SRC_SUM=$($HASH < "$TARGET") || die 3 "cannot read $TARGET"
    DEST_SUM=$($HASH < "$DEST") || die 3 "cannot read $DEST"
    [ "$SRC_SUM" = "$DEST_SUM" ] || die 3 "the copy differs from the source; left in place: $DEST"
    echo "archived: $DEST"
    echo "files: 1 (SHA-256 identical to the source)"
    exit 0
fi

# ---- a directory ----------------------------------------------------------
SRC=$(cd "$TARGET" && pwd -P) || die 1 "cannot enter $TARGET"

NAME=$(basename "$SRC")
DEST="$HERE/archive/$NAME-$STAMP"

# The backup lives in $HERE/archive. If that place is inside the target, the
# copy would descend into itself. Only target == current directory has a clean
# answer (skip the top-level backup directories); every other such target (a
# parent of the current directory, or ./archive itself) is refused.
INSIDE=no
if [ "$SRC" = "$HERE" ]; then
    INSIDE=top
elif [ -e "$HERE/archive" ] && [ "$SRC" -ef "$HERE/archive" ]; then
    # The same directory as ./archive under another spelling (./Archive on a
    # case-insensitive filesystem), which the path comparison below misses.
    die 1 "the target is the backup directory itself ($HERE/archive); run this from outside it"
else
    PREFIX=$SRC
    [ "$SRC" = "/" ] && PREFIX=""
    case "$DEST/" in
        "$PREFIX"/*) die 1 "the backup would be created inside the target ($SRC); run this from the target itself or from outside it" ;;
    esac
fi

[ ! -e "$DEST" ] || die 1 "already exists: $DEST"
# No -p on the last component: if $DEST appeared meanwhile, mkdir fails
# instead of copying into an existing directory.
mkdir -p "$HERE/archive" && mkdir "$DEST" || die 2 "cannot create $DEST"

# When the target is the current directory, leave out its archive/ and
# archived/ by name, and also whichever top-level entry is the same directory
# as the backup directory. Names alone miss ./Archive on a case-insensitive
# filesystem, so entries are compared with -ef (same device and inode, after
# resolving symlinks), which does not depend on how a path is spelled.
EXCLUDE=""
if [ "$INSIDE" = top ]; then
    ARCHIVE_DIR=$(cd "$HERE/archive" && pwd -P) || die 2 "cannot enter $HERE/archive"
    for entry in "$SRC"/* "$SRC"/.[!.]* "$SRC"/..?*; do
        [ -d "$entry" ] || continue
        name=${entry##*/}
        case "$name" in archive|archived) continue ;; esac
        if [ "$entry" -ef "$ARCHIVE_DIR" ]; then
            EXCLUDE=$name
            break
        fi
    done
fi
# The same name as a find pattern, with \ * ? [ ] escaped so it matches only
# itself. With nothing extra to leave out it repeats "archive", which changes
# nothing, so the find commands below need no conditional arguments.
EXCLUDE_PAT=archive
[ -z "$EXCLUDE" ] || EXCLUDE_PAT=$(printf '%s' "$EXCLUDE" | sed 's/[][\\*?]/\\&/g')

# Copy the top-level entries one batch at a time; find exits non-zero if any
# cp does (POSIX: -exec ... {} +).
if [ "$INSIDE" = top ]; then
    (cd "$SRC" && find . -mindepth 1 -maxdepth 1 ! -name archive ! -name archived \
        ! -name "$EXCLUDE_PAT" -exec sh -c 'dest=$1; shift; cp -pR "$@" "$dest"/' sh "$DEST" {} +) \
        || die 2 "copy failed; partial copy left in place: $DEST"
else
    (cd "$SRC" && find . -mindepth 1 -maxdepth 1 \
        -exec sh -c 'dest=$1; shift; cp -pR "$@" "$dest"/' sh "$DEST" {} +) \
        || die 2 "copy failed; partial copy left in place: $DEST"
fi

# SHA-256 of every regular file, as "<hash>  ./relative/path", sorted by path.
if [ "$INSIDE" = top ]; then
    SRC_SUMS=$(cd "$SRC" && find . \( -path ./archive -o -path ./archived \
        -o -path "./$EXCLUDE_PAT" \) -prune -o -type f -exec $HASH {} + | LC_ALL=C sort -k 2) \
        || die 3 "cannot hash the source; copy left in place: $DEST"
else
    SRC_SUMS=$(cd "$SRC" && find . -type f -exec $HASH {} + | LC_ALL=C sort -k 2) \
        || die 3 "cannot hash the source; copy left in place: $DEST"
fi
DEST_SUMS=$(cd "$DEST" && find . -type f -exec $HASH {} + | LC_ALL=C sort -k 2) \
    || die 3 "cannot hash the copy; left in place: $DEST"

if [ "$SRC_SUMS" != "$DEST_SUMS" ]; then
    echo "archive-files: the copy differs from the source (< source, > copy):" >&2
    diff <(printf '%s\n' "$SRC_SUMS") <(printf '%s\n' "$DEST_SUMS") | grep '^[<>]' | head -20 >&2
    die 3 "verification failed; copy left in place: $DEST"
fi

COUNT=0
[ -z "$DEST_SUMS" ] || COUNT=$(printf '%s\n' "$DEST_SUMS" | wc -l | tr -d ' ')

echo "archived: $DEST"
echo "files: $COUNT (SHA-256 identical to the source)"
if [ "$INSIDE" = top ]; then
    echo "left out: ./archive and ./archived (the current directory's own backups)"
    [ -z "$EXCLUDE" ] || echo "left out: ./$EXCLUDE (the same directory as ./archive)"
fi
exit 0
