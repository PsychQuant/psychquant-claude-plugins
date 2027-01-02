## Design Principle: Non-Interference

From version 3.0.0 all safari-browser commands default to non-interference — users can do other things simultaneously.

- Nothing comes to the front without `--foreground`, `--native` or `--allow-hid`; no keyboard or mouse control
- No system dialogs
- No sounds (`screencapture -x`)

Version 2.9.0 brings Safari to the front without a flag for `open`, `tab new` and the plain `upload`.

New commands must be classified by interference level before implementation.
Full spec: project repo `openspec/specs/non-interference/spec.md`
