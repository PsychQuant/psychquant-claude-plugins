#!/bin/bash
# Tests for /archive-first:archive-files (scripts/archive-files.sh) and for the
# plugin's documentation staying in step with what the plugin ships (#159).
# Run from repo root: bash tests/archive-first/test_archive_files.sh
#
# Everything happens in a temporary directory; nothing under $HOME is touched.

set -uo pipefail

PASS=0
FAIL=0
REPO=$(pwd -P)
PLUGIN="$REPO/plugins/archive-first"
SCRIPT="$PLUGIN/scripts/archive-files.sh"
WORK=$(mktemp -d)
trap 'chmod -R u+rwx "$WORK" 2>/dev/null; rm -rf "$WORK"' EXIT

ok()   { echo "  ✅ PASS: $1"; ((PASS++)); }
bad()  { echo "  ❌ FAIL: $1"; ((FAIL++)); }
check() { # check <name> <command...>   passes when the command succeeds
    local name="$1"; shift
    if "$@" >/dev/null 2>&1; then ok "$name"; else bad "$name"; fi
}
same_mtime() { [ ! "$1" -nt "$2" ] && [ ! "$1" -ot "$2" ]; }

# A project with an old file, a nested old file, a dotfile, a name with a
# space, a symlink, and a nested directory that happens to be called archive.
make_project() {
    local dir="$1"
    mkdir -p "$dir/sub" "$dir/docs/archive"
    echo "alpha" > "$dir/a.txt"
    echo "beta" > "$dir/sub/b.txt"
    echo "hidden" > "$dir/.env.example"
    echo "spaced" > "$dir/my notes.txt"
    echo "nested" > "$dir/docs/archive/old.md"
    ln -s a.txt "$dir/link-to-a"
    touch -t 202001020304 "$dir/a.txt" "$dir/sub/b.txt" "$dir/sub"
}

echo ""
echo "=== archive-first: archive-files ==="
echo ""

# --- 1. the documentation matches what the plugin ships --------------------------
echo "--- documentation ---"
README="$PLUGIN/README.md"
CMD="$PLUGIN/commands/archive-files.md"
missing=""
for name in $(grep -ohE '/archive-first:[a-z-]+' "$README" "$PLUGIN"/commands/*.md "$PLUGIN/hooks/hooks.json" | sed 's#/archive-first:##' | sort -u); do
    [ -f "$PLUGIN/commands/$name.md" ] || missing="$missing $name"
done
if [ -z "$missing" ]; then ok "every /archive-first:<name> mentioned is a file in commands/"; else bad "commands mentioned but not shipped:$missing"; fi
for name in archive-files archived-lock archived-unlock; do
    check "README documents /archive-first:$name" grep -q "/archive-first:$name" "$README"
done
for event in $(grep -oE '(Pre|Post)ToolUse' "$README" | sort -u); do
    check "README mentions $event and hooks.json has it" jq -e --arg e "$event" '.hooks | has($e)' "$PLUGIN/hooks/hooks.json"
done
check "README does not promise an immutable flag" bash -c '! grep -qiE "chflags|immutable flag|\(locked\)" "$1"' _ "$README"
check "the command runs the bundled script" grep -q 'scripts/archive-files.sh' "$CMD"
check "the command does not create ./archived" bash -c '! grep -qE "mkdir[^|;&]*archived|cp -r " "$1"' _ "$CMD"
check "the command description names archive/" grep -qE '^description: .*archive/' "$CMD"
check "plugin.json and marketplace.json agree on version and description" jq -e -n \
    --slurpfile p "$PLUGIN/.claude-plugin/plugin.json" --slurpfile m "$REPO/.claude-plugin/marketplace.json" \
    '($m[0].plugins[] | select(.name=="archive-first")) as $e | $e.version == $p[0].version and $e.description == $p[0].description'
check "CHANGELOG has an entry for the plugin.json version" bash -c 'grep -q "^## \[$(jq -r .version "$1/.claude-plugin/plugin.json")\]" "$1/CHANGELOG.md"' _ "$PLUGIN"

echo ""
if [ ! -f "$SCRIPT" ]; then
    bad "plugins/archive-first/scripts/archive-files.sh exists (the remaining tests need it)"
    echo ""
    echo "=== Results: $PASS passed, $FAIL failed ==="
    exit 1
fi

# --- 2. explicit target -----------------------------------------------------
echo "--- explicit target ---"
ROOT="$WORK/t1"; mkdir -p "$ROOT"; make_project "$ROOT/proj"
out=$(cd "$ROOT" && bash "$SCRIPT" ./proj 2>&1); rc=$?
dest=$(printf '%s\n' "$out" | sed -n 's/^archived: //p')
check "exit 0" [ "$rc" -eq 0 ]
check "copy is under ./archive/proj-<timestamp>" bash -c '[[ "$1" =~ ^"$2"/archive/proj-[0-9]{8}-[0-9]{6}$ ]] && [ -d "$1" ]' _ "$dest" "$(cd "$ROOT" && pwd -P)"
check "./archived is not created" [ ! -e "$ROOT/archived" ]
check "file modification time kept" same_mtime "$ROOT/proj/a.txt" "$dest/a.txt"
check "nested file modification time kept" same_mtime "$ROOT/proj/sub/b.txt" "$dest/sub/b.txt"
check "directory modification time kept" same_mtime "$ROOT/proj/sub" "$dest/sub"
check "dotfile copied" [ -f "$dest/.env.example" ]
check "name with a space copied" [ -f "$dest/my notes.txt" ]
check "symlink copied as a symlink" [ -L "$dest/link-to-a" ]
check "a nested directory named archive inside the target is copied" [ -f "$dest/docs/archive/old.md" ]
check "reports 5 verified files" grep -q '^files: 5 (SHA-256 identical' <<<"$out"
check "no 'left out' line for an explicit target" bash -c '! grep -q "^left out:" <<<"$1"' _ "$out"

# --- 3. no argument: the current directory -----------------------------------
echo ""
echo "--- no argument (current directory) ---"
ROOT="$WORK/t2/proj"; mkdir -p "$WORK/t2"; make_project "$ROOT"
mkdir -p "$ROOT/archive/earlier-20250101-000000" "$ROOT/archived/legacy-20240101-000000"
echo "earlier" > "$ROOT/archive/earlier-20250101-000000/e.txt"
echo "legacy" > "$ROOT/archived/legacy-20240101-000000/l.txt"
out=$(cd "$ROOT" && bash "$SCRIPT" 2>&1); rc=$?
dest=$(printf '%s\n' "$out" | sed -n 's/^archived: //p')
check "exit 0" [ "$rc" -eq 0 ]
check "copy is under ./archive/proj-<timestamp>" bash -c '[[ "$1" =~ /archive/proj-[0-9]{8}-[0-9]{6}$ ]] && [ -d "$1" ]' _ "$dest"
check "the copy does not contain ./archive" [ ! -e "$dest/archive" ]
check "the copy does not contain ./archived" [ ! -e "$dest/archived" ]
check "file modification time kept" same_mtime "$ROOT/a.txt" "$dest/a.txt"
check "dotfile copied" [ -f "$dest/.env.example" ]
check "a nested directory named archive is still copied" [ -f "$dest/docs/archive/old.md" ]
check "reports 5 verified files" grep -q '^files: 5 (SHA-256 identical' <<<"$out"
check "says the backup directories were left out" grep -q '^left out: ./archive and ./archived' <<<"$out"
check "earlier backups are untouched" bash -c '[ "$(cat "$1/archive/earlier-20250101-000000/e.txt")" = earlier ] && [ "$(cat "$1/archived/legacy-20240101-000000/l.txt")" = legacy ]' _ "$ROOT"
check "'.' as the target behaves the same" bash -c 'cd "$1" && sleep 1 && out=$(bash "$2" . 2>&1) && d=$(sed -n "s/^archived: //p" <<<"$out") && [ -d "$d" ] && [ ! -e "$d/archive" ] && [ ! -e "$d/archived" ]' _ "$ROOT" "$SCRIPT"

# --- 4. verification compares contents ---------------------------------------
echo ""
echo "--- verification ---"
ROOT="$WORK/t3"; mkdir -p "$ROOT/fakebin"; make_project "$ROOT/proj"
REAL_CP=$(command -v cp)
# A cp that copies and then damages one file: same file count, same size, other bytes.
cat > "$ROOT/fakebin/cp" <<FAKE
#!/bin/bash
"$REAL_CP" "\$@" || exit \$?
for last; do :; done
[ -f "\$last/a.txt" ] && printf 'alphA\n' > "\$last/a.txt"
exit 0
FAKE
chmod +x "$ROOT/fakebin/cp"
out=$(cd "$ROOT" && PATH="$ROOT/fakebin:$PATH" bash "$SCRIPT" ./proj 2>&1); rc=$?
check "a copy with one changed file exits 3" [ "$rc" -eq 3 ]
check "the message names the differing file" grep -q 'a\.txt' <<<"$out"
check "no 'archived:' success line" bash -c '! grep -q "^archived:" <<<"$1"' _ "$out"
check "the differing copy is left in place" bash -c 'ls -d "$1"/archive/proj-* >/dev/null' _ "$ROOT"

# A cp that silently skips a file: the copy is one file short.
cat > "$ROOT/fakebin/cp" <<FAKE
#!/bin/bash
"$REAL_CP" "\$@" || exit \$?
for last; do :; done
[ -f "\$last/sub/b.txt" ] && mv "\$last/sub/b.txt" "\$last/../dropped-b.txt"
exit 0
FAKE
sleep 1
out=$(cd "$ROOT" && PATH="$ROOT/fakebin:$PATH" bash "$SCRIPT" ./proj 2>&1); rc=$?
check "a copy with a missing file exits 3" [ "$rc" -eq 3 ]

# A cp that fails.
printf '#!/bin/bash\nexit 1\n' > "$ROOT/fakebin/cp"
sleep 1
out=$(cd "$ROOT" && PATH="$ROOT/fakebin:$PATH" bash "$SCRIPT" ./proj 2>&1); rc=$?
check "a failing cp exits 2" [ "$rc" -eq 2 ]

# --- 5. targets that are refused ----------------------------------------------
echo ""
echo "--- refused targets ---"
ROOT="$WORK/t4"; mkdir -p "$ROOT/proj/inner"
out=$(cd "$ROOT" && bash "$SCRIPT" ./no-such-dir 2>&1); rc=$?
check "missing target exits 1" [ "$rc" -eq 1 ]
check "missing target creates no ./archive" [ ! -e "$ROOT/archive" ]
out=$(cd "$ROOT/proj/inner" && bash "$SCRIPT" .. 2>&1); rc=$?
check "a target that contains the current directory exits 1" [ "$rc" -eq 1 ]
check "…and creates no ./archive" [ ! -e "$ROOT/proj/inner/archive" ]
mkdir -p "$ROOT/other/archive/older-20250101-000000"
out=$(cd "$ROOT/other" && bash "$SCRIPT" ./archive 2>&1); rc=$?
check "the backup directory itself as the target exits 1" [ "$rc" -eq 1 ]
check "…and nothing is added to it" bash -c '[ "$(ls "$1")" = older-20250101-000000 ]' _ "$ROOT/other/archive"
out=$(cd "$ROOT" && bash "$SCRIPT" a b 2>&1); rc=$?
check "two arguments exit 1" [ "$rc" -eq 1 ]

# --- 6. a single file -----------------------------------------------------------
echo ""
echo "--- single file ---"
ROOT="$WORK/t5"; mkdir -p "$ROOT"; echo "draft" > "$ROOT/paper.tex"; touch -t 202001020304 "$ROOT/paper.tex"
out=$(cd "$ROOT" && bash "$SCRIPT" paper.tex 2>&1); rc=$?
dest=$(printf '%s\n' "$out" | sed -n 's/^archived: //p')
check "exit 0" [ "$rc" -eq 0 ]
check "copied to ./archive/paper.tex-<timestamp>" bash -c '[[ "$1" =~ /archive/paper\.tex-[0-9]{8}-[0-9]{6}$ ]] && [ -f "$1" ]' _ "$dest"
check "modification time kept" same_mtime "$ROOT/paper.tex" "$dest"

# --- 7. ./Archive on a case-insensitive filesystem ---------------------------------
# On macOS (case-insensitive by default) an existing Archive/ IS ./archive, so
# leaving out "archive" by name is not enough. Linux filesystems are
# case-sensitive, so ./archive is made a symlink to Archive/: both names then
# lead to one directory, as they would on macOS.
echo ""
echo "--- ./Archive is the same directory as ./archive ---"
ROOT="$WORK/t6/proj"; mkdir -p "$ROOT/Archive/earlier-20250101-000000"
echo "alpha" > "$ROOT/a.txt"
echo "earlier" > "$ROOT/Archive/earlier-20250101-000000/e.txt"
ln -s Archive "$ROOT/archive"
out=$(cd "$ROOT" && bash "$SCRIPT" 2>&1); rc=$?
dest=$(printf '%s\n' "$out" | sed -n 's/^archived: //p')
check "no argument: exit 0" [ "$rc" -eq 0 ]
check "no argument: the copy does not contain ./Archive" bash -c '[ -d "$1" ] && [ ! -e "$1/Archive" ]' _ "$dest"
check "no argument: the copy holds the other files" [ -f "$dest/a.txt" ]
check "no argument: reports 1 verified file" grep -q '^files: 1 (SHA-256 identical' <<<"$out"
check "no argument: says ./Archive was left out" grep -q '^left out: ./Archive ' <<<"$out"
check "no argument: Archive/ holds the earlier backup and the new one, nothing else" bash -c '[ "$(ls "$1/Archive" | wc -l)" -eq 2 ]' _ "$ROOT"
before=$(ls "$ROOT/Archive")
out=$(cd "$ROOT" && bash "$SCRIPT" ./Archive 2>&1); rc=$?
check "./Archive as the target exits 1" [ "$rc" -eq 1 ]
check "…and nothing is added to it" [ "$(ls "$ROOT/Archive")" = "$before" ]
# A name with find pattern characters is left out as that name only.
ROOT="$WORK/t7/proj"; mkdir -p "$ROOT/Ar[c]h*" "$ROOT/Ar[c]hX"
echo "keep" > "$ROOT/Ar[c]hX/k.txt"
ln -s 'Ar[c]h*' "$ROOT/archive"
out=$(cd "$ROOT" && bash "$SCRIPT" 2>&1); rc=$?
dest=$(printf '%s\n' "$out" | sed -n 's/^archived: //p')
check "a backup directory named with [ ] * : exit 0" [ "$rc" -eq 0 ]
check "…a sibling that its name would match as a pattern is still copied" [ -f "$dest/Ar[c]hX/k.txt" ]

# --- 8. targets whose name starts with - -------------------------------------------
echo ""
echo "--- names starting with - ---"
ROOT="$WORK/t8"; mkdir -p "$ROOT/-ddir"
echo "dash" > "$ROOT/-dash"; echo "inner" > "$ROOT/-ddir/f.txt"
out=$(cd "$ROOT" && bash "$SCRIPT" -dash 2>&1); rc=$?
dest=$(printf '%s\n' "$out" | sed -n 's/^archived: //p')
check "a file named -dash: exit 0" [ "$rc" -eq 0 ]
check "…copied to ./archive/-dash-<timestamp>" bash -c '[[ "$1" =~ /archive/-dash-[0-9]{8}-[0-9]{6}$ ]] && [ "$(cat "$1")" = dash ]' _ "$dest"
out=$(cd "$ROOT" && bash "$SCRIPT" -ddir 2>&1); rc=$?
dest=$(printf '%s\n' "$out" | sed -n 's/^archived: //p')
check "a directory named -ddir: exit 0" [ "$rc" -eq 0 ]
check "…copied to ./archive/-ddir-<timestamp>" bash -c '[[ "$1" =~ /archive/-ddir-[0-9]{8}-[0-9]{6}$ ]] && [ -f "$1/f.txt" ]' _ "$dest"

echo ""
echo "=== Results: $PASS passed, $FAIL failed ==="
[ "$FAIL" -eq 0 ] && exit 0 || exit 1
