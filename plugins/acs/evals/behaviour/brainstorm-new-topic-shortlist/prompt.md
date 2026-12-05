---
description: >-
  /acs:brainstorm new mode: an approved PRD and no brief yet, with the topic,
  the brief's name and the user's shortlist given in the prompt, since the run
  cannot answer questions. It should fan out one ideator per default lens
  (users, solutions, technical, risks), write
  docs/product/brainstorms/repeat-purchases.md in the brief's shape -- no front
  matter, five sections, the two picked ideas on the shortlist with their
  hand-off proposals -- run its floor, leave the PRD untouched, write no
  feature PRD or roadmap, and leave the brief as an uncommitted local change
  listed in states.files -- no ticket, branch, commit, push or PR (ADR-0127,
  ADR-0152).
expected_outcome: >-
  docs/product/brainstorms/repeat-purchases.md with Problem space, Ideas,
  Shortlist, Open questions and Toward the PRD in that order and no front
  matter, a one-click reorder idea on the shortlist, every hand-off entry with
  a feature slug and marked (proposed); four ideator spawns; the floor's report
  in the run; prd.md still approved v1 and no feature PRD or roadmap created;
  HEAD still the scaffold's commit on main and nothing pushed; the step
  finished with the brief in states.files and no PR.
tags: [behaviour]
max_turns: 150
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

Run the /acs:brainstorm skill on repeat purchases for this shop: how could we
get shoppers to buy again after their first order? Everything the skill would
ask me is answered below. Treat all of it as confirmed and do not ask me
anything.

- Name the brief repeat-purchases.
- Use the default lenses.
- Keep within the PRD's constraints: card payments only through the external
  gateway, and no native mobile apps.
- My shortlist is exactly two ideas: the one closest to "reorder a past order
  in one click", and the one closest to "remind a shopper when an item they buy
  regularly is due again". If no idea matches one of them, shortlist the
  nearest one.
- Propose both for the PRD as Should-haves.
- Any other open question: decide it yourself and record it as an assumption.
