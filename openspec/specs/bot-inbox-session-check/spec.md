# bot-inbox-session-check Specification

## Purpose

What the hook `inbox-check.sh` of the plugin `che-bot-toolkit` says about the last check of the Telegram inbox when a session starts.

## Requirements

### Requirement: The hook tells how long ago the inbox was checked

In a project with a `.bot-inbox-config.json`, the hook `inbox-check.sh` of the plugin `che-bot-toolkit` SHALL take the time of the offset file as the time of the last check, and SHALL name the whole hours since then when more than one hour has passed. On macOS it SHALL read that time with `/usr/bin/stat`, not with the `stat` that PATH finds first: in GNU coreutils its option `-f` means something else.

#### Scenario: The last check was some time ago

- **WHEN** no item waits for a review and the offset file exists
- **THEN** the hook names the whole hours since the last check, or prints nothing within the first hour

##### Example: hours since the last check

- **GIVEN** the `stat` of the system, or one without `-f` first on PATH
- **WHEN** the hook runs 2.5 hours after the last check, and half an hour after it
- **THEN** the first output contains `已過 2 小時`, the second is empty, and nothing goes to standard error

<!-- @trace
source: idd-208-system-file-tools
updated: 2026-12-24
code:
  - plugins/che-bot-toolkit/hooks/inbox-check.sh
  - plugins/safari-browser/hooks/check-cli.sh
  - tests/che-bot-toolkit/test_inbox_check.py
  - tests/safari-browser/test_check_cli.py
-->