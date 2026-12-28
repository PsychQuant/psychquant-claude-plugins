# safari-browser-pacing Specification

## Purpose

What the skill `safari-browser` says about pauses between requests to one site.

## Requirements

### Requirement: Pauses between requests come from the CLI

The skill `safari-browser` SHALL say to pause between requests when an agent goes through several pages or items of one site, and give `safari-browser wait --jitter cauchy` for it, with the first version that has it, the default bounds and median, how to set them, and what `--timeout`, `--allow-long-wait` and `--seed` mean there. For an older version, which refuses `--jitter`, it SHALL give a fixed `safari-browser wait` until the person updates it. It SHALL hold no formula of its own for a random pause. It SHALL give the load on the site and a block of the whole institution as the reason, not a way to stay unnoticed, and SHALL say to stop and tell the user when a site refuses.

#### Scenario: An agent goes through many pages

- **WHEN** the skill is loaded for work on many pages of one site
- **THEN** each pause is one command that the skill already allows, and has an upper limit

##### Example: the section about pauses

- **GIVEN** the file of the skill
- **WHEN** the test reads it
- **THEN** the commands of the section are `safari-browser wait --jitter cauchy`, alone and with `--min`, `--max` and `--median`; the text names v2.7.0, the default bounds and the three other options, and `safari-browser wait 5000` for an older version; the list of commands holds the first one; and the old formula and its wording are nowhere in the skill
