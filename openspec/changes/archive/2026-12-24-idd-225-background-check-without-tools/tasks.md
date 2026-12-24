## 1. Tests first

- [x] 1.1 `tests/che-bot-toolkit/test_inbox_check.py` with a fake `curl`, `security` and `claude`, and the reviewed list of `tests/repo/test_skills.py` without `*`; verification: they fail before this change.

## 2. Scripts and texts

- [x] 2.1 [after: 1.1] The script gets the messages, Messages of the group are data, The person who reviews asks the questions, Items wait until somebody reviews them, Only a checked answer is used, Every successful check leaves its time, and The log stays short: `inbox-daemon.sh`, `inbox-answer.py` and the skill; verification: `python3 tests/che-bot-toolkit/test_inbox_check.py`.
- [x] 2.2 [after: 1.1] The task is installed for any path: `inbox-install.sh` finds `claude`; verification: the same test.
- [x] 2.3 [after: 1.1] MCP tools have the names of the plugin: the skill `che-duckdb-mcp` lists its tools; verification: `python3 tests/repo/test_skills.py`.
- [x] 2.4 The texts of `mcp-tcc` name the services that a step is for; verification: `python3 tests/mcp-tcc/test_tcc.py`.
