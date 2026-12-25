## Problem

The first verification round of issue 181 found no defect in what the wrappers do, and these gaps around it.

- No test shows that a Mach-O file passes the new check of the download. The tests pass when the check refuses every published binary.
- Two scenarios of the specification still describe all eight wrappers, although five of them no longer read `plugin.json` and a wrapper with `.orphaned_at` does not install another version.
- The list of reasons for a failed download leaves out the new one, and the rule for version numbers does not say that the release of the binary has to exist first.
- After an uninstall a wrapper says that another version of the plugin was installed, which did not happen.
- The page in place of the binary was tested only with a stand-in for `curl`, and only for the address of the wanted version.
- The local server of the tests puts a path that it received into a header, which the code scanning of GitHub reports.

## Root Cause

Every release in the tests is a shell script. The scenarios were written before the wrappers differed.

## Proposed Solution

The tests install files with both kinds of Mach-O header, and run the real `curl` against a server that answers with a page. The two scenarios name the wrappers they are about. The message says that the copy of the plugin is no longer the installed one, which is true after an update, a rollback and an uninstall. The server builds its redirects from the paths it knows.

## Non-Goals

- The wrappers do not behave differently, apart from the text of one message.

## Success Criteria

- `python3 tests/binary-install/test_wrappers.py` passes, and fails when a wrapper no longer accepts either kind of Mach-O file, or does not check the file of the latest release.

## Impact

- Affected specs: plugin-binary-install
- Affected code:
  - Modified:
    - plugins/che-apple-notes-mcp/bin/che-apple-notes-mcp-wrapper.sh
    - plugins/che-duckdb-mcp/bin/che-duckdb-mcp-wrapper.sh
    - plugins/che-latex-mcp/bin/che-latex-mcp-wrapper.sh
    - plugins/che-pixel-mcp/bin/che-pixel-mcp-wrapper.sh
    - plugins/che-svg-mcp/bin/che-svg-mcp-wrapper.sh
    - plugins/che-things-mcp/bin/che-things-mcp-wrapper.sh
    - plugins/che-xcode-mcp/bin/che-xcode-mcp-wrapper.sh
    - plugins/che-zotero-mcp/bin/che-zotero-mcp-wrapper.sh
    - tests/binary-install/test_wrappers.py
    - .claude/rules/plugin-versioning.md
