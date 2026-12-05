# /acs:brainstorm — resuming an interrupted run

Open this when `context.reconcile` is true, or when `context.handoff_summary`
exists. A run that starts fresh and finishes in one session reads none of it.

If `context.reconcile` is true, verify recorded progress against reality BEFORE
continuing:

1. Re-read `steps/brainstorm/iter-*/*-message.xml`, the slice plans
   (`iter-1/ideator-slices.json`, `iter-<n>/reviewer-slices.json`), the role
   reports (`iter-1/ideator-<lens>.json`, `iter-<n>/author.json`,
   `iter-<n>/reviewer-<slice>.md`, `iter-<n>/reviewer-floor.md`) and the notes
   (`iter-1/authoring-<lens>.md`, the joined `iter-<n>/authoring.md`).
2. Re-read `<brief>`: does it match what the last author result claims?
3. Pick up at the first missing piece:
   - a planned lens with no `authoring-<lens>.md` → re-run ONLY that ideator
     slice, then join (`acs.py notes merge`) — slices that reported are kept;
   - joined notes but a shortlist the ledger does not record → ask the grouped
     question (User interaction); `clarify.py list` shows what is answered;
   - an answered shortlist and no author result → author, iteration 1;
   - an author result with no review → run the review: a reviewer slice whose
     report is missing re-runs alone, and the floor re-runs (it is cheap);
   - a review with findings and no later author result → author, next
     iteration, with those findings as `<context>`.
   A resume never re-runs an ideator slice whose notes exist.
4. If the last review passed, skip straight to Delivery and Finish.

If `context.handoff_summary` exists, read it (and
`steps/brainstorm/handoff-context.md` if present), do a light reconcile of
the same checks, and continue from where it points.
