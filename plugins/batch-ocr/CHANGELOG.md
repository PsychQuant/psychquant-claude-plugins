# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- **`batch-ocr` uses `bestocr` of [bestOCR](https://github.com/bestLocalAI/bestOCR) in place of `macdoc ocr`**, which macdoc 0.17.0 removed. Install `bestocr` first (a Mac with Apple silicon); without it the script stops before it does anything, and says how to install it. `macdoc`, `pdftoppm` and an SSH tunnel are no longer needed. (#228)
- `bestocr` reads a whole PDF, so a PDF has all of its text or none. There are no files for single pages any more. (#228)
- The pages stay on this Mac: `cloud.*` engines are not accepted, and `bestocr` does not get the API keys of the providers. (#228)
- `--session` and `BATCH_OCR_SESSION_ID` take a new name only, with letters, digits, `-` and `_`. A name that is there stops the script, so the files of an earlier run stay as they are. (#232)
- `/batch-ocr-resume` and `/batch-ocr-status` take the folder of the PDFs. They asked for a session id, which does not tell where the session is, so `/batch-ocr-resume` always failed. `batch-ocr.sh` names the folder when PDFs are left. (#221)
- The skill no longer pre-approves every Bash command. Claude Code asks before it runs `batch-ocr.sh`, as it already did for the commands: their rules matched nothing and are gone. (#147)
- The skill and `/batch-ocr` no longer let Claude write files without asking. The script writes the files. (#222)

### Added
- `--engine`, `--lang`, `--math`, `--doc-type`, `--document-class` and `--priority`, which go to `bestocr`. (#228)
- A text of an older version that lacks pages is named in the log, as far as the files of its pages show it. It is not changed. (#231)

### Removed
- `--parallel`, `--host`, `--remote-host` and `--model`. The script stops and says why. `bestocr` reads one PDF at a time, uses the Ollama server at `localhost:11434` only, and has one model for each engine. The variables `BATCH_OCR_PARALLEL`, `BATCH_OCR_HOST`, `BATCH_OCR_REMOTE_HOST` and `BATCH_OCR_MODEL` have no effect. (#228)
- `ensure-tunnel.sh`, which ended the process that had its port. (#228)

### Fixed
- Pages that worked only in the second try were missing from the text, with exit status 0, and later runs skipped the PDF. (#231)
- No file in the folder of a PDF is deleted or renamed. Before, images there could be. A text that is there is never overwritten, also with `--resume`. (#232)
- A quotation mark in the name of a folder or a PDF, or a long name, no longer stops the OCR. (#221)
- A `<name>.md` that becomes a symbolic link to an empty or missing file while the PDF is read stays as it is. (#236)
- `/batch-ocr-status` without a session id takes the session that started last. It took the largest name, which can be one that you chose with `--session`. (#236)
- A second run in the same second gets `-2` behind the name of its session. It stopped and asked for another name. (#236)
- A `.batch-ocr` that is a symbolic link stops the script before it writes a file. It wrote the log and the texts to where the link goes. `/batch-ocr-status` no longer reads through such a link, or through one in place of a session or of its log. (#240)

### Files of 0.1.0
- A `<name>.md` that is there counts as done. The images and texts of single pages and the old sessions are not used any more, and they are not touched.

## [0.1.0] - 2026-05-07

### Added
- Initial release of `batch-ocr` plugin (#6 in `psychquant-claude-plugins`)
- 3 commands: `/batch-ocr <dir>`, `/batch-ocr-resume`, `/batch-ocr-status`
- 1 skill: `batch-ocr` (full pipeline workflow + idempotency rules + migration path)
- 2 scripts:
  - `scripts/batch-ocr.sh` — orchestrator (Phase 1 split → Phase 2 parallel OCR → Phase 3 merge → 1-round retry)
  - `scripts/ensure-tunnel.sh` — SSH tunnel health-check + auto-reconnect
- Idempotency rules:
  - Skip PDF if final `<name>.md` already non-empty
  - Skip page OCR if `page-N.png.md` already exists
  - `--resume` flag forces re-OCR of pages without corresponding `.md`
- Configuration via CLI flags or `BATCH_OCR_*` env vars: `parallel` (4), `host` (localhost:11500), `model` (glm-ocr), `dpi` (200), `remote_host` (kyle)
- Structured logs in `<input-dir>/.batch-ocr/<session-id>/log` with `failures.log` + `permanent_failures.log`

### Notes
- Currently uses `xargs -P` for parallelism. When `macdoc ocr --parallel N` (PsychQuant/macdoc#73) lands, Phase 2 will migrate to use that natively.
- Source 77-PDF transcript OCR campaign (~100 lines of one-off pipeline shell) consolidated into reusable plugin.
