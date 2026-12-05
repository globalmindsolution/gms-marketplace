---
description: >-
  /acs:brainstorm refine mode: an approved PRD and a committed brief,
  docs/product/brainstorms/repeat-purchases.md, holding four ideas (users-1,
  solutions-1, technical-1, risks-1) with users-1 shortlisted. The prompt asks
  for ideas from one new lens, merchants, and adds the merchants idea closest
  to a merchant-run loyalty discount to the shortlist. It should spawn the
  merchants ideator, edit the brief in place -- every existing idea kept under
  its id, a merchants-<n> idea added, users-1 still shortlisted beside the new
  pick with its hand-off entry -- run its floor, create no second brief, leave
  the PRD untouched, write no feature PRD or roadmap, and leave the brief as an
  uncommitted change in states.files -- no branch, commit, push or PR
  (ADR-0127, ADR-0152).
expected_outcome: >-
  docs/product/brainstorms/repeat-purchases.md, still without front matter,
  keeps users-1, solutions-1, technical-1 and risks-1 and adds at least one
  merchants-<n> idea; its Shortlist holds the one-click reorder and a
  merchants idea, each with a Toward the PRD entry; one merchants ideator
  spawned; the floor's report in the run; no other file under
  docs/product/brainstorms/; prd.md still approved v1 and no feature PRD or
  roadmap created; HEAD still the scaffold's commit on main and nothing
  pushed; the step finished with the brief in states.files and no PR.
tags: [behaviour]
max_turns: 150
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

Run the /acs:brainstorm skill to refine our repeat-purchases brief,
docs/product/brainstorms/repeat-purchases.md. Everything the skill would ask me
is answered below. Treat all of it as confirmed and do not ask me anything.

- Refine that brief; do not start a new one.
- Add ideas from one new lens only: merchants -- what the shop's merchants
  could run themselves to bring shoppers back.
- Keep the one-click reorder on the shortlist, and add the new merchants idea
  closest to "a loyalty discount the merchant runs". If no idea matches it,
  shortlist the nearest merchants idea.
- Propose the merchants idea for the PRD as a Could-have.
- Any other open question: decide it yourself and record it as an assumption.
