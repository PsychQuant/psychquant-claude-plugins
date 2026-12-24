# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- The skill no longer pre-approves every Bash command. Claude Code asks before it runs `batch-ocr.sh`, as it already did for the commands: their rules matched nothing and are gone. (#147)
- `/batch-ocr-resume` and `/batch-ocr-status` take the folder of the PDFs. They asked for a session id, which does not tell where the session is, so `/batch-ocr-resume` always failed. `batch-ocr.sh` names the folder when pages are left. (#221)
- The skill and `/batch-ocr` no longer let Claude write files without asking. The script writes the files. (#222)
- A PDF whose split ended early is split again, and it counts as a failure. Before, only the pages that were there got into the text, with exit status 0. (#221)
- A quotation mark in the name of a folder or a PDF, or a long name, no longer stops the OCR of all pages. (#221)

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
