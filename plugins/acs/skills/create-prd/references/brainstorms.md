# /acs:create-prd — brainstorm briefs as input (ADR-0152)

`/acs:brainstorm` leaves its briefs at `<prd_dir>/brainstorms/<slug>.md`. This
skill finds them itself; the user never has to name one.

**Finding them.** At Start, after `<prd_dir>` is known, Glob
`<prd_dir>/brainstorms/*.md`. When `$ARGUMENTS` names one or more briefs, only
those are read; otherwise every brief found is. Each brief read goes into the
surveyor's `<inputs>` and every author's, and its repo-relative path into
`<constraint name="brainstorms">` (`;`-separated). No brief → the constraint is
`none` and nothing below applies.

**What a brief is — proposals, never facts.** A brief is exploratory and
unversioned. Read from it:

- `## Toward the PRD` — per shortlisted idea, a proposed feature slug, the goal
  it could serve, a candidate metric and a MoSCoW priority, each `(proposed)`;
- `## Shortlist` — who the idea serves, the problem, its value hypothesis and its
  riskiest assumption;
- `## Problem space` — the topic as the user framed it.

`## Ideas` outside the shortlist and `## Open questions` are context only: an
unpicked idea never becomes a feature, and an open question there stays open.

**The survey.** The surveyor records each brief read under `## Mode & evidence`
(path, shortlisted ids). For each hand-off entry the PRD does not already hold
(no feature with that slug in the hub's index), it drafts a `## Feature set` line
with the proposed slug, priority and goal, cited to the brief (`brainstorms/<slug>.md`
and the `### <id>` heading), and raises ONE open question per brief listing those
candidates — "carry these into the PRD, at these priorities?" — so the user
confirms, changes or drops each. A hand-off entry the PRD already holds is
recorded as reflected, with the hub line, and asks nothing. A riskiest assumption
of a confirmed idea is a candidate line for Constraints & assumptions, confirmed
in the same question.

**Answers, not the brief, put it in the PRD.** A feature, goal, metric or
priority drawn from a brief lands in the documents only once the user's answer
is recorded through the clarification ledger, so `## Answer fidelity` covers it
like any other answer. A candidate metric still marked `(proposed)` after the
answers is not a metric: the goal keeps asking for one. Nobody edits a brief —
it is `/acs:brainstorm`'s, and the reviewer flags a diff to one.
