# /acs:brainstorm — the brief and the notes

The ideators write the notes, the author writes the brief and completes the
notes, the reviewers and the floor (`brainstorm_check.py`) judge one against the
other. The floor parses the headings and the id lines below, so keep them exact.

## The brief — `<prd_dir>/brainstorms/<slug>.md`

Plain Markdown, **no front matter**: a brief is exploratory, never versioned or
approved (ADR-0152). Five `## ` sections, in this order:

```markdown
# Brainstorm — <topic>

## Problem space

The problem, who has it, the constraints and what is off the table, as the
request, its documents and the answers (C-n) frame them. Nothing invented.

## Ideas

### <theme the author groups ideas under>

- **users-2** Saved-for-later list — shoppers park items without losing them _(users)_
- **solutions-1** Shareable wishlists — a link a friend can buy from _(solutions; merges users-4)_

## Shortlist

### users-2 Saved-for-later list

- Who: returning shoppers who browse on mobile and buy on desktop
- Problem: carts expire, so items are lost between sessions
- Value hypothesis: more returning shoppers complete a purchase
- Riskiest assumption: shoppers come back to a list at all
- Cheapest test: a "save" button that only counts clicks for two weeks
- Size: M (estimate)

## Open questions

- What the user still has to decide, each one answerable on its own.

## Toward the PRD

Proposals for /acs:create-prd — nothing below is decided until a PRD run
confirms it with the user.

### users-2 Saved-for-later list

- Feature slug: saved-for-later
- Serves: a candidate goal, in the user's words
- Candidate metric: 15% of returning shoppers use the list within 90 days (proposed)
- Priority: Should (proposed)
```

- **Ideas** lists EVERY idea the notes hold, by its id, grouped under `### `
  themes the author chooses. A bullet starts `- **<id>** <title> — <pitch>`; an
  idea merged into another is named on the surviving bullet (`merges <id>`), so
  no id disappears. Ids are `<lens>-<n>` and never renumbered, also in refine mode.
- **Shortlist** holds one `### <id> <title>` entry per idea the user picked —
  exactly those, no more — each with the six fields above (`Who`, `Problem`,
  `Value hypothesis`, `Riskiest assumption`, `Cheapest test`, `Size`). A size is
  always an estimate and says so. No pick → the section holds one line starting
  `None —` with the reason (the answer that said so).
- **Toward the PRD** holds one `### <id> <title>` entry per shortlisted idea and
  nothing else: a kebab-case `Feature slug`, what it `Serves`, a `Candidate
  metric` (value + unit + timeframe) and a MoSCoW `Priority`, each marked
  `(proposed)` where it is a proposal. An empty shortlist → `None —` here too.
- **refine** mode edits the brief in place: existing ideas keep their ids and
  text unless an answer changes them; new ideas are added; the shortlist and the
  hand-off reflect the latest answers.

## The notes — `steps/brainstorm/iter-<n>/authoring.md`

Each ideator writes `iter-1/authoring-<lens>.md` with these sections; the join
keeps each heading once, its slices' bodies in order:

- **`## Problem space`** — the slice's reading of the topic, each fact cited to
  `requirements.md`, a document, the PRD or the code (`path:line`).
- **`## Ideas`** — one `### <lens>-<n> <title>` per idea, then: `- Pitch:`,
  `- Who:`, `- Problem:`, `- Why it might work:` (with its source, or `assumption:`
  and why), `- Riskiest assumption:`, `- Size: S|M|L (estimate)`.
- **`## Open questions`** — only what the user can settle.

The author completes the joined notes in place on iteration 1 (on iteration 2+
it writes `iter-<n>/authoring.md`, the previous notes carried forward):

- **`## Answer fidelity`** — one line per `answered`/`assumed` entry of
  `clarifications.json`: `- C-<n> — <slug>.md — "<verbatim anchor from the
  brief>"`, or `- C-<n> N/A: <why this answer produces no text in the brief>`
  (the PRD folder, for one). Every ledger id appears exactly once.
- **`## Deviations`** — each merge of two ideas and each departure from the
  notes, with the answer (`C-<n>`) or finding that drove it.
- **`## Findings addressed`** (iteration 2+) — each review finding and the
  change that fixed it.

**What the floor checks** (`brainstorm_check.py`, rules in its docstring): the
five sections, present and in order; every idea id unique; every shortlist and
hand-off entry naming an idea of `## Ideas`, each shortlist entry with its six
fields and its hand-off entry, each hand-off entry with a kebab-case feature
slug; with `--plan`, every idea of the notes still in the brief; with
`--clarifications`, every answer's anchor found in the brief.
