# Contributing a Playbook Skill

Playbook skills live next to the main `safari-browser` skill and document how to accomplish a specific operation on a specific website using `safari-browser` commands. Claude Code auto-surfaces them when a user's intent matches a skill's `description`.

This doc is the quick reference for contributors. The authoritative spec is `openspec/specs/playbook-skills/spec.md` in the safari-browser repo.

## Directory naming

```
skills/
  safari-browser/SKILL.md       ← main skill (pre-existing)
  safari-<site>-<action>/SKILL.md   ← playbook skills for one site
  <kind>-<action>/SKILL.md          ← playbook skills for a kind of page (only `forms-fill` at present)
```

- Use the pattern `safari-<site>-<action>` for a playbook about one site.
- Use `<kind>-<action>` for a playbook about a kind of page that many sites have. `<kind>` is a lowercase plural noun (`forms`). The specification lists these playbooks by name; at present `forms-fill` is the only one, and another one needs a change of the specification first.
- `<site>` is a lowercase kebab-case fragment of the domain (`plaud.ai` → `plaud`, `github.com` → `github`, `icloud.com` → `icloud`).
- `<action>` is a lowercase verb describing the operation (`upload`, `star`, `login`).
- Keep the layout flat. `skills/plaud/upload/SKILL.md` (nested) will NOT be discovered by Claude Code's skill loader and is rejected by the convention.
- The `safari-` prefix is required for a playbook about one site: it prevents collisions with other plugins that might ship skills for the same site (for example, a Chrome-based plaud tool). A skill of a plugin is called by the name of the plugin too (`safari-browser:forms-fill`), so `forms-fill` cannot take the place of another plugin's skill; its description says that it is for Safari.

## Frontmatter contract

Each `SKILL.md` begins with exactly these three YAML keys:

```yaml
---
name: safari-plaud-upload
description: "Upload audio files to Plaud via Safari. Use when the user asks to upload a recording to Plaud or add tracks to a Plaud folder. Upload only: it does not start transcription."
allowed-tools:
  - Bash(safari-browser documents *)
  - Bash(safari-browser get *)
  - Bash(safari-browser snapshot *)
  - Bash(safari-browser click *)
  - Bash(safari-browser upload *)
  - Bash(safari-browser wait *)
---
```

Rules:

- `name` MUST equal the enclosing directory name.
- `description` MUST NOT exceed 200 characters, MUST mention "Safari", and MAY include an action clause followed by trigger phrases (e.g., "Upload audio files to Plaud via Safari. Use when ..."). Without the "Safari" keyword, Claude may auto-surface the playbook when the user is actually using a Chrome-based tool.
- `allowed-tools` MUST have one `Bash(safari-browser <subcommand> *)` entry for each subcommand that the playbook uses, and no other `Bash` entry. Leave out the subcommands that can write a file or change more than the page (`js`, `exec`, `screenshot`, `save-image`, `save-pdf`, `pdf`, `pdf-cache get`, `dialog save-pdf`, `self-update`, `setup`, `daemon`, `mcp`, `script run`, `script save`): the user is asked before each of these runs. Every entry must be in the list of `tests/repo/test_allowed_tools.py`.

## SKILL.md body — six ordered sections

The body MUST contain exactly these six level-2 headings, in this order:

```markdown
## When to use
## Preconditions
## Steps
## Error handling
## Verification
## Gotchas
```

What goes in each:

| Section | Purpose |
|---|---|
| `When to use` | Concrete trigger phrases and situations; narrow enough to avoid false activation. |
| `Preconditions` | Required login state, tab state, input files, permissions. Written so the user can satisfy them without reading the author's mind. |
| `Steps` | Numbered `safari-browser` invocations; each step includes the expected result so failures are diagnosable. |
| `Error handling` | Common failure modes and how to branch. |
| `Verification` | How the agent confirms success (URL change, visible element, response text). |
| `Gotchas` | Site-specific framework quirks, selector traps, anti-bot surprises, reactive-title resets, etc. |

## Generalized seeds, not personal workflows

A playbook MUST work for any user who installs the plugin and satisfies the `Preconditions`. Do NOT hardcode a specific account, plan tier, regional URL, or folder name — surface those in `Preconditions` so users can adapt them.

If your workflow cannot be generalized, keep it as a user-local playbook at `~/.claude/skills/safari-<site>-<action>/SKILL.md`, or `~/.claude/skills/<kind>-<action>/SKILL.md` for a kind of page, instead of shipping it in the plugin.

## User-local override

Users can override or extend plugin-hosted playbooks by placing their own `SKILL.md` at `~/.claude/skills/safari-<site>-<action>/SKILL.md`, or at `~/.claude/skills/<kind>-<action>/SKILL.md` (the list of the specification is for the plugin only), using the same naming, frontmatter, and body structure. Claude Code's native skill loading handles discovery — the plugin adds no custom precedence logic.

## Review checklist

Before opening a PR that adds a playbook, verify each item:

- [ ] Directory name matches `safari-<site>-<action>` exactly, or is a `<kind>-<action>` name that the specification lists.
- [ ] `name` in frontmatter matches directory name.
- [ ] `description` is ≤200 characters and mentions "Safari" (single or multiple clauses both fine).
- [ ] `allowed-tools` has one entry for each `safari-browser` subcommand, and `python3 tests/repo/test_allowed_tools.py` passes.
- [ ] Body contains the six headings in the specified order.
- [ ] Every section is non-empty.
- [ ] `Preconditions` lists every assumed state, not just "user is logged in".
- [ ] `Steps` include expected results, not just commands.
- [ ] `Verification` is concrete (a URL pattern, an element, a response) — not "check that it worked".
- [ ] No hardcoded personal identifiers or account-specific URLs.

A reviewer should walk through each scenario in `openspec/specs/playbook-skills/spec.md` against your SKILL.md before merging.
