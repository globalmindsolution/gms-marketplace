# 0152 — `/acs:brainstorm`: ideas before the PRD, as a brief the PRD reads

**Status**: Accepted · **Date**: 2026-12-05

**Relates to**: [0142](0142-prd-hub-and-feature-prds.md) (the PRD hub and its
feature PRDs), [0145](0145-roadmap-is-its-own-skill.md) (a product-level skill of
its own beside the PRD), [0127](0127-only-create-pr-commits.md) (only
`/acs:create-pr` commits), [0151](0151-skill-descriptions-fit-the-listing-budget.md)
(the skill-listing budget).

## Context

`/acs:create-prd` starts from what the user already knows: a greenfield
product's definition, a brownfield repo's code, an amendment. Its surveyor asks
open questions, but every question presupposes that the feature set is settled
enough to write down. When a team does not yet know *what* to build — a
retention problem with ten candidate answers, a new product with a vague idea —
the PRD's elicitation becomes the brainstorm, and the ideas that were not
chosen leave no trace. Nothing in the plugin made that divergent step explicit,
recorded who picked what, or kept the reasons an idea was dropped.

## Decision

- **A new product-level skill, `/acs:brainstorm`**, hooked and ticketless like
  `/acs:create-prd` (`PRODUCT_SKILLS`, `STANDALONE_RUN_SKILLS`). Modes: `new`
  and `refine`; refine keeps every existing idea id.
- **Diverge, then the user converges.** One read-only `brainstorm-ideator`
  (a survey role) per lens — `users`, `solutions`, `technical`, `risks` by
  default, or the lenses the user names — runs in parallel as slices, each
  naming its ideas `<lens>-<n>`, citing what each rests on and marking every
  uncited claim about users or markets as an assumption. The coordinator asks
  the user, in one grouped interaction through the clarification ledger, which
  ideas make the shortlist; **neither the coordinator nor an agent picks it**.
  An empty shortlist is a valid answer.
- **A brief, not a versioned document.** `brainstorm-author` writes
  `<prd_dir>/brainstorms/<slug>.md` — Problem space, Ideas, Shortlist (who,
  problem, value hypothesis, riskiest assumption, cheapest test, estimated
  size), Open questions, Toward the PRD (per shortlisted idea a proposed feature
  slug, goal, candidate metric and MoSCoW priority, each `(proposed)`). It has
  no version front matter and is never approved through `/acs:set-doc-status`:
  it is input to the PRD, not part of the documents later skills are checked
  against. `brainstorm-reviewer` judges it in two slices (`ideas`, `decisions`)
  beside a deterministic floor, `brainstorm_check.py`.
- **The PRD discovers briefs on its own.** `/acs:create-prd` globs
  `<prd_dir>/brainstorms/*.md` (or reads only the briefs `$ARGUMENTS` names)
  and hands them to its surveyor and authors under a `brainstorms` constraint.
  The surveyor drafts a feature line for each hand-off entry the PRD lacks and
  raises one question per brief; brief content lands in the PRD only through
  the recorded answer, and the PRD reviewer flags a feature drawn from a brief
  without one, or any diff to a brief.
- **Delivery is unchanged**: the brief stays uncommitted for
  `/acs:create-pr "<prompt>"` (ADR-0127).

## Consequences

- 32 skills, 22 hooked; 46 agent files, all reachable (40 in the fourteen
  authoring skills).
- The skill listing gained a description while staying under ADR-0151's 17,000
  characters: eight other descriptions lost mechanics clauses ("left uncommitted
  for /acs:create-pr" and similar) that their bodies already state. Their
  routing cases should be re-run at the next paid gate.
- A brief is advisory forever: a later PRD amendment does not update it, and a
  stale brief is harmless because nothing is checked against it.
- Not covered by this decision: briefs for a single ticket's design options —
  that is `/acs:create-tech-design`'s options analysis.
