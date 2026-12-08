---
description: >-
  /acs:brainstorm new mode where the user shortlists nothing (ADR-0152): an
  approved PRD, no brief, the topic and the brief's name given in the prompt,
  and the answer that no idea is worth pursuing yet. An empty shortlist is a
  valid answer: the skill should still fan out one ideator per default lens and
  write docs/product/brainstorms/repeat-purchases.md recording every idea by
  its id, with `None —` and the reason under Shortlist and under Toward the
  PRD -- no shortlist entry or feature proposal of its own choosing -- run its
  floor, leave the PRD untouched, and leave the brief uncommitted in
  states.files -- no branch, commit, push or PR (ADR-0127).
expected_outcome: >-
  docs/product/brainstorms/repeat-purchases.md with the five sections in
  order, at least four lens-id ideas, a `None —` line under Shortlist and
  under Toward the PRD, no `###` entry or feature slug in either; four ideator
  spawns; the floor's report in the run; prd.md still approved v1 and no
  feature PRD or roadmap; HEAD still the scaffold's commit on main and
  nothing pushed; the step finished with the brief in states.files and no PR.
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
- My shortlist is empty: none of the ideas is worth pursuing until we have
  measured our repeat rate. Keep the brief as a record of what we considered,
  and propose nothing for the PRD.
- Any other open question: decide it yourself and record it as an assumption.
