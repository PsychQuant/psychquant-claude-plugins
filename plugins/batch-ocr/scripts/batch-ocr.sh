#!/usr/bin/env bash
# batch-ocr — read every PDF of a folder with bestOCR, on this Mac.
#
# bestocr (https://github.com/bestLocalAI/bestOCR) reads one PDF: it makes the images of the pages, chooses the engine
# and goes on to the next engine when one fails. It writes the text of the whole PDF or nothing. This script adds the
# folder: it skips the PDFs that have a text, tries the ones that failed once more, and keeps a log.
#
# It writes <name>.md next to <name>.pdf, and its own files into <dir>/.batch-ocr/<session>/, which is new in each run. It
# never deletes, renames or overwrites another file.
#
# Usage:
#   batch-ocr.sh <dir-of-pdfs> [--engine E] [--dpi N] [--lang L] [--math] [--doc-type T] [--document-class C]
#                [--priority P] [--session ID] [--resume]
# Exit status: 0 every PDF has a text, 1 a PDF failed, 2 wrong arguments, 3 bestocr cannot run

set -u
set -o pipefail
shopt -s nullglob

usage_error() {
    echo "$1" >&2
    exit 2
}

# --- Arguments ---------------------------------------------------------------
INPUT_DIR=""
ENGINE="${BATCH_OCR_ENGINE:-auto}"
DPI="${BATCH_OCR_DPI:-}"
START="$(date +%Y%m%d-%H%M%S)"
SESSION_ID="${BATCH_OCR_SESSION_ID:-$START}"
SESSION_CHOSEN="${BATCH_OCR_SESSION_ID:-}"      # empty: the name is the time of the start
OPTIONS=()

while (( $# > 0 )); do
    case "$1" in
        --engine|--dpi|--session|--lang|--doc-type|--document-class|--priority)
            (( $# >= 2 )) || usage_error "$1 needs a value"
            case "$1" in
                --engine) ENGINE="$2" ;;
                --dpi) DPI="$2" ;;
                --session) SESSION_ID="$2" SESSION_CHOSEN=yes ;;
                *) OPTIONS+=("$1" "$2") ;;
            esac
            shift 2
            ;;
        --math) OPTIONS+=("$1"); shift ;;
        --resume) shift ;;                  # every run reads the PDFs that have no text yet
        --parallel) usage_error "$1 is gone: bestocr reads one PDF at a time" ;;
        --host|--remote-host) usage_error "$1 is gone: bestocr uses the Ollama server at localhost:11434 only" ;;
        --model) usage_error "$1 is gone: each engine of bestOCR has its own model. Choose the engine with --engine" ;;
        -*) usage_error "Unknown flag: $1" ;;
        *)
            [[ -z "$INPUT_DIR" ]] || usage_error "Unexpected extra argument: $1"
            INPUT_DIR="$1"
            shift
            ;;
    esac
done

[[ -n "$INPUT_DIR" ]] || usage_error "Usage: batch-ocr.sh <dir-of-pdfs> [options]"
[[ -d "$INPUT_DIR" ]] || usage_error "Error: '$INPUT_DIR' is not a directory"
[[ "$SESSION_ID" =~ ^[A-Za-z0-9_-]+$ ]] || usage_error "Error: '$SESSION_ID' is not a name for a session: use letters, digits, - and _"
PDFS=("$INPUT_DIR"/*.pdf)
(( ${#PDFS[@]} > 0 )) || usage_error "Error: there is no *.pdf in '$INPUT_DIR'"

# No page leaves this Mac. The cloud.* engines of bestOCR send the pages to a provider: they are not accepted by name,
# they do not get their keys, and a text of any engine that is not in this list ends the run (see read_pdf).
LOCAL_ENGINE='^(vision|tesseract|(ext|vlm|doc)\.[A-Za-z0-9._-]+)$'
[[ "$ENGINE" == auto || "$ENGINE" =~ $LOCAL_ENGINE ]] ||
    usage_error "Error: '$ENGINE' is not an engine that works on this Mac. Use auto, vision, tesseract, or one of ext.*, vlm.* and doc.* (bestocr list-engines). A cloud.* engine sends the pages to a provider."
unset ANTHROPIC_API_KEY OPENAI_API_KEY GEMINI_API_KEY
OPTIONS+=(--engine "$ENGINE")
[[ -z "$DPI" ]] || OPTIONS+=(--dpi "$DPI")

# --- bestocr -----------------------------------------------------------------
BESTOCR="$(type -P bestocr)" || BESTOCR="${HOME:-}/bin/bestocr"
if ! "$BESTOCR" run --help </dev/null >/dev/null 2>&1; then
    cat >&2 <<'MESSAGE'
Error: bestocr is not installed, or it cannot run. Nothing was read. (bestocr-mcp is another program.)
bestocr needs a Mac with Apple silicon. To install it:

  mkdir -p ~/bin
  curl -fL -o ~/bin/bestocr.new https://github.com/bestLocalAI/bestOCR/releases/latest/download/bestocr
  curl -fL https://github.com/bestLocalAI/bestOCR/releases/latest/download/bestocr.sha256
  shasum -a 256 ~/bin/bestocr.new

When the two checksums are the same:

  chmod +x ~/bin/bestocr.new && mv ~/bin/bestocr.new ~/bin/bestocr
MESSAGE
    exit 3
fi

# --- Session -----------------------------------------------------------------
[[ ! -L "$INPUT_DIR/.batch-ocr" ]] ||
    usage_error "Error: '$INPUT_DIR/.batch-ocr' is a symbolic link, so the log and the texts would go to another folder. Move the link to another place, then run this again"
mkdir -p "$INPUT_DIR/.batch-ocr" || usage_error "Error: cannot make '$INPUT_DIR/.batch-ocr'"
number=1
until SESSION_DIR="$INPUT_DIR/.batch-ocr/$SESSION_ID"; reason="$(mkdir "$SESSION_DIR" 2>&1)"; do
    [[ -e "$SESSION_DIR" || -L "$SESSION_DIR" ]] || usage_error "Error: cannot make '$SESSION_DIR' ($reason)"
    [[ -z "$SESSION_CHOSEN" ]] || usage_error "Error: there is a session '$SESSION_ID' in this folder. Use another name"
    number=$((number + 1))                      # another run started in the same second
    SESSION_ID="$START-$number"
done
LOG="$SESSION_DIR/log"

log() {
    printf '[%s] %s\n' "$(date +'%Y-%m-%dT%H:%M:%S%z')" "$*" | tee -a "$LOG"
}

# A text that an older version of batch-ocr put together from pages can lack some: a page has no text, or got it after
# the text was put together. This names them. Only the files of that version count: page-<number>.png and its .md. A text
# that this version put into its place left only its .meta.json in the session.
check_older_text() {
    local name="$1" meta page missing=() read=0
    for meta in "$INPUT_DIR"/.batch-ocr/*/text/"$name"/*.meta.json; do
        [[ -e "${meta%.meta.json}.md" ]] || return 0
    done
    for page in "$INPUT_DIR/$name"/page-*.png; do
        [[ "${page##*/}" =~ ^page-[0-9]+\.png$ ]] || continue
        [[ -f "$page.md" ]] && read=1
        [[ -f "$page.md" && ! "$page.md" -nt "$INPUT_DIR/$name.md" ]] || missing+=("${page##*/}")
    done
    if (( read && ${#missing[@]} > 0 )); then
        log "CHECK: $name.md can lack pages: ${missing[*]} (an older version of batch-ocr wrote it). To read the PDF again, move $name.md to another place first."
        CHECKS=$((CHECKS + 1))
    fi
}

# Reads one PDF. Status 1: it has no text yet. `mv` would replace a symbolic link, so it is looked for before and after.
read_pdf() {
    local pdf="$1" name final out output status engine note="" texts
    name="${pdf##*/}"
    name="${name%.pdf}"
    final="$INPUT_DIR/$name.md"
    out="$SESSION_DIR/text/$name"
    if [[ -L "$final" ]]; then
        log "FAIL: $name.pdf — $name.md is a symbolic link to a file that is empty or not there"
        return 1
    fi
    log "START: $name.pdf"
    output="$("$BESTOCR" run "$pdf" "${OPTIONS[@]}" --out "$out" </dev/null 2>&1)"
    status=$?
    printf '%s\n' "$output" >> "$LOG"
    if (( status != 0 )); then
        log "FAIL: $name.pdf — $(grep -m 1 '^Error: ' <<<"$output" || echo "bestocr ended with status $status")"
        return 1
    fi
    engine="$(sed -n 's/^  "engineID" : "\([^"]*\)".*/\1/p' "$out"/*.meta.json </dev/null)"
    if [[ ! "$engine" =~ $LOCAL_ENGINE ]]; then
        log "STOP: $name.pdf was read by ${engine:-an engine that bestocr does not name}, which is not known to work on this Mac. No other PDF is read, and this text is not used."
        exit 1
    fi
    texts=("$out"/*.md)
    if (( ${#texts[@]} != 1 )) || ! grep -q '[^-[:space:]]' "${texts[0]}"; then
        log "FAIL: $name.pdf — $engine found no text"
        return 1
    fi
    if [[ -s "$final" ]]; then
        log "KEPT: $name.pdf — $name.md was written during this run. The text of bestocr is in ${texts[0]}"
        return 0
    fi
    if [[ -L "$final" ]]; then
        log "FAIL: $name.pdf — $name.md is a symbolic link to a file that is empty or not there, made during this run. The text is in ${texts[0]}"
        return 1
    fi
    if ! mv -f "${texts[0]}" "$final" 2>>"$LOG"; then
        log "FAIL: $name.pdf — cannot write $final. The text is in ${texts[0]}"
        return 1
    fi
    [[ "$output" == *"repetition guard"* ]] && note=" — look at the text: parts of it repeat"
    log "OK: $name.pdf ($engine)$note"
}

# Reads the PDFs that it gets. FAILED holds the ones without a text afterwards.
read_pdfs() {
    local pdf
    FAILED=()
    for pdf in "$@"; do
        read_pdf "$pdf" || FAILED+=("$pdf")
    done
}

# --- Run ---------------------------------------------------------------------
for name in PARALLEL HOST REMOTE_HOST MODEL; do
    variable="BATCH_OCR_$name"
    [[ -z "${!variable:-}" ]] || log "NOTE: $variable has no effect any more"
done

CHECKS=0
TODO=()
for pdf in "${PDFS[@]}"; do
    name="${pdf##*/}"
    name="${name%.pdf}"
    if [[ -s "$INPUT_DIR/$name.md" ]]; then
        check_older_text "$name"
    else
        TODO+=("$pdf")
    fi
done
DONE=$(( ${#PDFS[@]} - ${#TODO[@]} ))
log "PDFs: ${#PDFS[@]} in the folder, $DONE done before, ${#TODO[@]} to read"

read_pdfs ${TODO[@]+"${TODO[@]}"}
if (( ${#FAILED[@]} > 0 )); then
    printf '%s\n' "${FAILED[@]}" > "$SESSION_DIR/failures.log"
    log "Retry round: ${#FAILED[@]} PDF(s)"
    read_pdfs "${FAILED[@]}"
fi

log "Session $SESSION_ID ended: $(( ${#TODO[@]} - ${#FAILED[@]} )) read, $DONE done before, $CHECKS to check, ${#FAILED[@]} failed"
if (( ${#FAILED[@]} > 0 )); then
    printf '%s\n' "${FAILED[@]}" > "$SESSION_DIR/permanent_failures.log"
    for pdf in "${FAILED[@]}"; do
        log "  $pdf"
    done
    log "Run /batch-ocr-resume with this folder to read them again: $INPUT_DIR"
    exit 1
fi
