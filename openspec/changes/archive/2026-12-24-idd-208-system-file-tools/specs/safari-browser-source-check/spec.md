## ADDED Requirements

### Requirement: File times are read with the tools of the system

When the installed program cannot say which commit it was built from, the hook compares the time of its file with the time of the last code commit. It SHALL read and write these times with `/usr/bin/stat` and `/bin/date`, not with the commands of those names that PATH finds first: in GNU coreutils the options `-f` of `stat` and `-r` of `date` mean something else.

#### Scenario: The program cannot say which commit it was built from

- **WHEN** the installed program names no commit and its file is older than the last code commit
- **THEN** the hook says that the program is older than its source, with both times

##### Example: GNU tools first on PATH

- **GIVEN** the time zone of Taipei, a program that reports `unknown` whose file is from 2026-01-02 08:00, a last code commit from 2026-01-05 08:00, and a `stat` without `-f` and a `date` without `-r` for seconds first on PATH
- **WHEN** the hook runs
- **THEN** the output contains `older than its source (binary 2026-01-02 08:00, source 2026-01-05 08:00)`, and nothing goes to standard error
