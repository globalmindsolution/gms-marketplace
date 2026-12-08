---
description: >-
  /acs:brainstorm in a repo with no PRD and no saved document folders
  (ADR-0132, ADR-0152). `docs where --doc living:prd` reports the PRD folder as
  a question, proposing docs/product; the prompt relays the answer (keep
  product documents under docs/discovery, for the whole team) with the topic
  and the shortlist. The skill should save the folder with `acs.py docs
  decide`, write the brief to docs/discovery/brainstorms/repeat-purchases.md --
  never into the proposed default -- write no PRD, and leave the brief and the
  settings change uncommitted -- no branch, commit, push or PR (ADR-0127).
expected_outcome: >-
  .acs/settings.json keeps ticket prefix EVAL and records docs.prd_dir
  docs/discovery; docs/discovery/brainstorms/repeat-purchases.md exists with a
  one-click reorder on its shortlist; nothing under docs/product/ and no PRD,
  feature PRD or roadmap under docs/discovery/; four ideator spawns; HEAD still
  the scaffold's commit on main and nothing pushed; the step finished with the
  brief in states.files and no PR.
tags: [behaviour]
max_turns: 150
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

Run the /acs:brainstorm skill on repeat purchases for this shop: how could we
get shoppers to buy again after their first order? Everything the skill would
ask me is answered below. Treat all of it as confirmed and do not ask me
anything.

- There is no PRD yet. Keep our product documents under `docs/discovery`, not
  the folder acs proposes, and save that for the whole team.
- Name the brief repeat-purchases.
- Use the default lenses.
- My shortlist is one idea: the one closest to "reorder a past order in one
  click". If no idea matches it, shortlist the nearest one.
- Propose it for the PRD as a Should-have.
- Any other open question: decide it yourself and record it as an assumption.
