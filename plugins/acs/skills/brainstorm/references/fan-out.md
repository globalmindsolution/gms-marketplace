# /acs:brainstorm — spawning, messages and the fan-out

Open this before the first spawn of a run and keep to it for every phase after.

**Spawn in the foreground and wait on the result, never on a clock.** Pass
`run_in_background: false` to the Agent tool: the phase's `<result>` is your
next input. If the runtime moves an agent to the background anyway, wait for its
completion notification — never poll with `sleep` loops.

All messages follow `the SubagentStop hook's message check`; the `phase=` of
every task and result is the role (`ideator`, `author`, `reviewer`). On an
invalid message, re-request it once; if still invalid, fail the run with the
validation error recorded in `errors`.

Every phase output is persisted at the phase boundary, BEFORE the next phase
starts: the SubagentStop hook snapshots each returned message to
`steps/brainstorm/iter-<n>/<role>-message.xml` (`<role>-<slice>-message.xml`
for a slice); if that snapshot is missing (a host that does not fire the hook),
write the `<task>` and `<result>` there yourself through `acs.py write`.
Decomposition is YOURS alone — subagents never spawn subagents.

## Slices

| Phase | Sliced? | One slice owns | Files it writes |
|---|---|---|---|
| ideator | always, one per lens | one lens and the ids `<lens>-<n>` | `iter-1/authoring-<lens>.md`, `iter-1/ideator-<lens>.json` |
| author | never | — the brief is one document whose sections cross-reference ids | `<brief>`, `iter-<n>/author.json`, the notes |
| reviewer | always, two slices | its dimensions (`review-slices.md`) | `iter-<n>/reviewer-<slice>.md` |

- **Slice id on the wire.** Each parallel instance's `<task>` carries
  `slice="<id>"` and its `<result>` echoes it. An ideator slice id is its lens
  (`users`, `solutions`, `technical`, `risks`, or a lens the user named) — short,
  lowercase, letters, digits and hyphens only, because it names files.
- **Slice plan first.** Before spawning, write the plan through `acs.py write`
  to `steps/brainstorm/iter-<n>/<role>-slices.json` (`{"<id>": [<the lens or the
  dimension numbers it owns>], …}`), so a resume knows which slices were planned.
- **One message, the cap, waves.** Spawn every instance of a phase in ONE
  message, at most `settings.parallel.max_agents` (default 4) per message;
  beyond it, waves of that size, each wave one message, joined once after the
  last.
- **The join is a command, never prose-merging by you.** `acs.py notes merge`
  joins slice files by `## ` heading into the one file every downstream reader
  reads (`iter-1/authoring.md` for ideators, `iter-<n>/reviewer.md` for
  reviewers), and refuses when an input is missing — a missing slice is a failed
  slice, re-run once; if it fails again, the run fails with its error.
- **No integration pass.** The ideator slices share no file and their ids cannot
  collide; overlap between two lenses' ideas is the author's to merge in the
  brief (recorded under the merged idea), and the user's to confirm in the
  shortlist — that is the synthesis, so no extra writer runs.
