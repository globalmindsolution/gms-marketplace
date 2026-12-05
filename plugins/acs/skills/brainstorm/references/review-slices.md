# /acs:brainstorm — reviewer slices, the floor, the join and the pass rule

Open this before every review. The review has nine check dimensions (numbered in
`brainstorm-reviewer.md`, which stays their definition). The one a script
settles is not an agent's: **the `floor` is yours**, run with Bash in the SAME
message as the reviewer spawns. The rest run as two slices, each a fresh
instance of `acs:brainstorm-reviewer` whose task carries `slice="<id>"` and
`<constraint name="dimensions">` naming the numbers it owns:

| Slice | Dimensions | Owns the run of |
|---|---|---|
| `ideas` | 1 faithful to the problem space, 2 breadth and distinctness, 3 grounding of every idea, 9 iteration 2+ regression (its own dimensions) | the fresh read of `## Problem space` and `## Ideas` against `requirements.md`, the notes and the repo |
| `decisions` | 4 the shortlist is the user's, 5 decision-ready shortlist entries, 6 an honest hand-off, 7 refine-mode diff discipline, 9 iteration 2+ regression (its own dimensions) | the read of `## Shortlist`, `## Open questions` and `## Toward the PRD` against `clarifications.json`, and `git diff -- "<brief>"` in refine mode |
| `floor` | 8 shape and accounting | run by YOU, no agent, exactly once per iteration |

**The floor:**

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/brainstorm_check.py" --brief "<brief>" \
  --plan <partition>/steps/brainstorm/iter-<n>/authoring.md \
  --clarifications <partition>/clarifications.json
```

Each stderr `source:line: [rule] message` is one blocking finding of dimension
`shape`; exit 2 is itself one, so a broken invocation never passes. Write
`iter-<n>/reviewer-floor.md` (through `acs.py write`, as every file below) — a
`## Shape and accounting` section with the exact command and its output, then
`## Findings` — so the join reads it like a slice's report.

Write `iter-<n>/reviewer-slices.json` (the two slices; the floor is not a
slice), spawn both slices in ONE message beside the floor and wait for both.
Grounding policing applies in every slice. Then **de-duplicate**: drop a finding
that cites the same location and the same defect as another slice's, keeping the
higher severity, and record every drop under `## De-duplicated findings` in
`iter-<n>/reviewer-dedup.md` (`none` when nothing was dropped). Join:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/acs.py" notes merge \
  --out <partition>/steps/brainstorm/iter-<n>/reviewer.md \
  <partition>/steps/brainstorm/iter-<n>/reviewer-ideas.md \
  <partition>/steps/brainstorm/iter-<n>/reviewer-floor.md \
  <partition>/steps/brainstorm/iter-<n>/reviewer-decisions.md \
  <partition>/steps/brainstorm/iter-<n>/reviewer-dedup.md
```

**Pass rule for sliced reviewers:** the iteration passes only if EVERY slice
returned `status="completed"` with zero blocking findings and the floor found
nothing. Any slice's or the floor's finding blocks the iteration, and all of
them go to the next author. A slice that failed or returned no usable result
fails the iteration — never "pass with a missing slice"; re-run that slice once,
and if it fails again the iteration counts as failed with its error as a finding.
