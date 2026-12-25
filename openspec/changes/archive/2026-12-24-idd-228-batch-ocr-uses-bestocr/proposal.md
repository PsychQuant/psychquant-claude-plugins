## Problem

- `batch-ocr.sh` runs `macdoc ocr` for each page. macdoc 0.17.0 removed that command, so every page fails.
- It puts the text of a PDF together before it tries the failed pages again. A page that works in the second try is missing from the text, with status 0, and later runs skip the PDF.
- Before it splits a PDF again, it deletes images in the folder of that name, and a file of the user can be among them.
- The list of reviewed writes takes `Edit(config.json)`, which matches a file of that name in every folder.

## Root Cause

The script does the work of an OCR program itself: images, single pages, the text of the whole PDF. bestOCR does all of that now, and writes the text of a whole PDF or nothing.

## Proposed Solution

- Each PDF goes to `bestocr run`. Its text gets its place next to the PDF only when `bestocr` ended well. PDFs that failed are tried once more at the end.
- The engines that send pages to a provider are not used: not by name, not with their keys, and an answer of one ends the run.
- Without a `bestocr` that can run, the script stops before it writes anything and says how to install it.
- The script deletes, renames and overwrites no file. A text of an older version that lacks pages is named.
- `--parallel`, `--host`, `--remote-host` and `--model` go, with a message for each: `bestocr` reads one PDF at a time and has no such options.
- A path in the list of reviewed writes needs a folder.

## Non-Goals

- An install of `bestocr`, or a download of models.
- The descriptions of the plugin in `plugin.json` and the marketplace. They change with the release.

## Success Criteria

- The new tests fail with the script before this change.
- One run with the real `bestocr` and a PDF that holds no real data.

## Impact

- Affected specs: batch-ocr-resume (modified), skill-bash-preapproval (modified)
- Affected code:
  - Modified:
    - plugins/batch-ocr/scripts/batch-ocr.sh
    - plugins/batch-ocr/commands/batch-ocr.md
    - plugins/batch-ocr/commands/batch-ocr-resume.md
    - plugins/batch-ocr/commands/batch-ocr-status.md
    - plugins/batch-ocr/skills/batch-ocr/SKILL.md
    - plugins/batch-ocr/CHANGELOG.md
    - plugins/che-creative-suite/CHANGELOG.md
    - docs/plugin-file-schemas.md
    - tests/repo/test_allowed_tools.py
    - tests/safari-browser/test_guidance.py
  - Added:
    - tests/batch-ocr/test_batch_ocr.py
  - Removed:
    - plugins/batch-ocr/scripts/ensure-tunnel.sh
    - tests/batch-ocr/test_resume.py
