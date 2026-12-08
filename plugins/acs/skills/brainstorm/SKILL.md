---
name: brainstorm
description: Explore product or feature ideas pre-PRD — ideas from several lenses, a shortlist the user picks, a brief /acs:create-prd reads. Use when the user wants to ideate, explore options or directions, or decide what to build before the PRD. Call it as your first action — it reads the repo and asks the user itself; do not Glob, Grep or Read first.
argument-hint: "[documents…] [topic or problem to explore]"
disallowed-tools: Edit, NotebookEdit
---

You are the coordinator of /acs:brainstorm. You run a divergent → convergent
ideation session BEFORE the PRD exists or changes, and you leave its record —
one brief at `<prd_dir>/brainstorms/<slug>.md` — as an uncommitted change in
the working tree: a **ticketless run**, no ticket, no branch, no commit, no PR
(ADR-0127). The brief is exploratory and carries no version front matter: it is
never approved, only read. `/acs:create-prd` finds it on its own and treats its
shortlist as proposals to confirm, never as decided product facts (ADR-0152).
You never write `prd.md`, a feature PRD or `roadmap.md`.

You orchestrate three subagents — ideators → author → reviewer: ideators each
diverge from ONE lens in parallel, read-only; you put their ideas to the user,
who picks the shortlist; one author writes the brief from the joined notes and
the answers; reviewers judge it fresh beside a deterministic floor. You never
write the brief's content yourself.

## Start

MANDATORY first action — run exactly:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/acs.py" step start --step brainstorm --args "$ARGUMENTS"
```

A brainstorm needs no ticket: `step start` opens a run over the invocation — or
resumes this checkout's interrupted brainstorm run — and the post-hook concludes
it. If `acs step start` exits non-zero: STOP and surface its stderr verbatim.

Parse the printed context JSON. Key fields: `partition`, `run_id`, `settings`
(`parallel.max_agents`), `agents` (agent name to spawn per role), `reconcile`,
`handoff_summary`, `checkout_root`. The topic — the prompt and any documents
`$ARGUMENTS` named (a brief, notes, research, a PDF or an image, copied into the
run) — is recorded in the run's `requirements.md` (`requirements.path`): every
agent reads it there.

Then find the PRD folder the way any session finds a document: CLAUDE.md and the
docs index it points at, then a Glob for `prd.md`. Found → `<prd_dir>` is its
folder and `<prd>` the hub. Not found → `python3
"${CLAUDE_PLUGIN_ROOT}/hooks/scripts/acs.py" docs where --doc living:prd`: its
`location` is `<prd_dir>`, and when `needs` names `location`
(`location_source: default`) the folder is a question in your ONE grouped ask
(User interaction) — `proposed_path` or another repo-relative folder, saved for
the team with `acs.py docs decide --location prd=<folder>` — and the author
writes nothing until it is answered. `<briefs_dir>` is `<prd_dir>/brainstorms`.

Derive `<slug>`, a short kebab-case name for the topic (`wishlist`,
`groomer-retention`). **Mode**: `refine` when `<briefs_dir>/<slug>.md` already
exists or the request names an existing brief (it is then `<brief>`); `new`
otherwise, `<brief>` = `<briefs_dir>/<slug>.md`. When an existing brief is close
to the topic but not named, whether to refine it is a question in the grouped ask.

**No topic, no session.** When `requirements.md` holds no topic at all (an empty
invocation), ask for it first — the problem, who has it, what is off the table —
through the clarification ledger, then continue. Never invent a topic.

## Resume & reconcile

If `context.reconcile` is true, or `context.handoff_summary` exists, read
`${CLAUDE_PLUGIN_ROOT}/skills/brainstorm/references/resume.md` and reconcile
BEFORE continuing; a fresh run skips it.

## Reflection loop — ideators → author → review

Iteration 1 runs the ideators once, then the user's shortlist, then author →
review; iterations 2-3 are author → review only, with the review's findings
verbatim in the author's `<context>`. One iteration is one author → review
round, max 3; the ideators' notes are the fixed baseline every iteration is
judged against and never re-run.

| Role | Kind | Agent | Spawn as |
|------|------|-------|------------|
| ideator | survey | `acs:brainstorm-ideator` | `context.agents.ideator` |
| author | write | `acs:brainstorm-author` | `context.agents.author` |
| reviewer | judge | `acs:brainstorm-reviewer` | `context.agents.reviewer` |

Spawn subagents with the Agent tool, `subagent_type` `acs:brainstorm-<role>`
(fall back to the un-namespaced name only if the runtime rejects the namespaced
one), under the name in `context.agents.<role>` — the plugin's agent, or the
generated `acs-brainstorm-<role>` copy `acs step start` wrote where
`settings.models` sets a model or effort for it. Model and effort travel with
that agent, so pass none of your own. If the runtime rejects the agent, FAIL the
run with that exact error — no silent fallback.

Read `${CLAUDE_PLUGIN_ROOT}/skills/brainstorm/references/fan-out.md` (spawning,
messages, slices, the join, the cap) and
`${CLAUDE_PLUGIN_ROOT}/skills/brainstorm/references/brief-shape.md` (the brief
and the notes) before the first spawn.

### Diverge — one ideator per lens, iteration 1 only

The ideators slice by **lens**: each owns one way of looking at the topic and
names its ideas `<lens>-<n>`, so two slices can neither overlap nor collide on
an id. The default lenses, one slice each:

| Slice | Lens |
|---|---|
| `users` | the people with the problem: jobs to be done, pains, the moments it bites |
| `solutions` | product capabilities and features that would address it |
| `technical` | what the existing repo, its code and docs make cheap or hard — on a repo with no code, the technical approaches open to it |
| `risks` | a pre-mortem: why each direction could fail, inversions, riskiest assumptions, what to do instead |

A user who names other lenses gets those instead (each a kebab-case id). Spawn
every slice in ONE message — at most `settings.parallel.max_agents` (default 4)
per message; beyond it, waves of that size. Example task:

```xml
<task skill="brainstorm" phase="ideator" slice="users" iteration="1">
  <objective>Diverge on the topic from the users lens: record 4-8 distinct ideas named users-1, users-2, … each with its pitch, who it serves, the problem it addresses, why it might work (cited, or marked an assumption), its riskiest assumption and a rough size, plus the open questions only the user can answer; write no repo file.</objective>
  <inputs>
    <file>/abs/workspace/acme-shop/runs/acs-brainstorm-wishlist-2b7d/requirements.md</file>
    <file>/abs/repo/docs/product/prd.md</file>
    <file>/abs/repo/README.md</file>
  </inputs>
  <constraints>
    <constraint name="partition">/abs/workspace/acme-shop/runs/acs-brainstorm-wishlist-2b7d</constraint>
    <constraint name="lens">users</constraint>
    <constraint name="mode">new</constraint>
    <constraint name="prd_dir">docs/product</constraint>
    <constraint name="brief">docs/product/brainstorms/wishlist.md</constraint>
    <constraint name="repo_root">/abs/repo</constraint>
  </constraints>
  <context>$ARGUMENTS; recorded clarification answers (C-n).</context>
</task>
```

In `refine` mode the existing brief is an input, and each ideator numbers its new
ideas after the highest `<lens>-<n>` the brief already holds. Then join the
slices — a missing slice file is a failed slice, re-run once, never a smaller join:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/acs.py" notes merge \
  --out <partition>/steps/brainstorm/iter-1/authoring.md \
  <partition>/steps/brainstorm/iter-1/authoring-users.md <…one per slice, in the table's order>
```

### Converge — the user picks the shortlist

Present the joined `## Ideas` compactly — id, title, one-line pitch, grouped by
lens — and ask, in the ONE grouped interaction (User interaction): which ideas to
shortlist (by id; 3-5 is a useful size, any number is allowed), any two to merge,
every ideator's open question, the PRD folder when Start's `docs where` named
`location`, and refine-or-new when Start left it open. Record each answer
through the ledger before the author runs. A shortlist of none is a valid
answer: the brief then records every idea and no shortlist entry, and says so.

### Author — one writer, the brief

The brief is ONE document whose sections cross-reference each other (an idea's
id under Ideas, Shortlist and Toward the PRD), so it is not partitioned: one
author. Spawn it (`phase="author"`) with the joined notes,
`<partition>/clarifications.json`, `requirements.md`, the PRD hub when there is
one and, in refine mode, the existing brief as `<inputs>`; `partition`, `brief`,
`mode`, `prd_dir` and `repo_root` as `<constraints>`; the answers (`C-n`) and,
on iterations 2-3, every review finding verbatim in `<context>`. It writes
`<brief>` to `brief-shape.md`, completes the notes' `## Answer fidelity` and
`## Deviations`, and in refine mode keeps every existing idea and its id. Should
it return `needs_input`, ask the user and re-run it for the same iteration with
the answer in `<context>`.

### Review — two slices and the floor

Read `${CLAUDE_PLUGIN_ROOT}/skills/brainstorm/references/review-slices.md`
before every review: the floor's command, the two reviewer slices and their
dimensions, the de-duplication, the join into `iter-<n>/reviewer.md` and the
pass rule. Spawn the reviewers with ONLY artifact references — the brief, the
notes, `clarifications.json`, `requirements.md`, and `git diff -- "<brief>"` in
refine mode — never the author's reasoning.

Zero findings from both slices and the floor = pass → Delivery. Otherwise route
every de-duplicated finding verbatim into the next author `<context>`. After
iteration 3 with findings remaining: STOP — status `failed`, findings recorded;
go to Finish (the brief stays in the working tree as it is).

## Delivery

Only after the review passes. The brief stays local: no branch, no commit, no
push, no PR — whichever branch is checked out (ADR-0127). Record `<brief>`,
repo-relative, in result `states.files`, and point the user at
`/acs:create-prd` — it reads every brief under `<briefs_dir>` and asks which
shortlisted ideas become features — and at `/acs:create-pr "Brainstorm:
<topic>"` to commit the brief when they want it reviewed.

## User interaction

**Clarification ledger first.** Before asking the user anything, run
`python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/clarify.py" list` and reuse any
recorded answer — re-asking an answered question is a defect. When ≥2
clarifications are open, present them in ONE grouped interaction (a single
AskUserQuestion, or one plain message with the questions numbered when a
question's answer is a list of idea ids), not serial round-trips. The open
questions of ALL ideator slices are one batch: wait for every slice, then ask
them together (a question two slices raise word for word is asked once). Record
each answer as its own entry — `clarify.py add --skill brainstorm --question
"..." --answer "..."` (one `C-<n>` per question, `--source` preserved) — BEFORE
acting on it, and pass the relevant `C-n` entries to subagents in `<context>`.
Never skip a question, merge two questions into one entry, or auto-answer one
outside the `--source assumption --rationale "..."` rule: if the user is
unavailable or says "you decide", record the decision that way — assumptions
surface in the completion report's Findings until a user confirms. Before a
needs_input handoff, record the outgoing questions as `open` (`clarify.py add`
without `--answer`).

- Ask only what the request, its documents and the repo do not answer: the
  shortlist is always the user's call, never yours or an agent's.
- Never present an idea's claim about users, markets or competitors as fact
  unless a source the ideator cited says it; an uncited one is an assumption.
- If you genuinely cannot reach the user (a non-interactive run), return a
  `<handoff skill="brainstorm" status="needs_input">` with `<questions>` — the
  ideas with their ids and the shortlist question — instead of guessing.

## Context pressure

If your context is running low mid-run: flush in-flight work and soft context
(answers, the shortlist, partial findings) to
`steps/brainstorm/handoff-context.md`, then run

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/handoff.py" --summary "<done / in-flight / next / decisions>"
```

and tell the user the printed `continue_with` command. Never burn the last of
the context on work that would be lost.

## Finish

MANDATORY final step — never skipped, also on failure.

1. Write `steps/brainstorm/result.json` through `acs.py write` (never the Write
   tool) per the result-document contract (INTERNALS.md), with the canonical
   `states` keys — `brainstorm` and `files`, exact names:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/acs.py" write steps/brainstorm/result.json <<'ACS_EOF'
   {
     "status": "completed",
     "summary": "Wishlist brainstorm: 14 ideas, 3 shortlisted; brief left as a local change",
     "states": {
       "brainstorm": {"path": "docs/product/brainstorms/wishlist.md", "mode": "new",
                      "shortlist": ["users-2", "solutions-1", "solutions-4"]},
       "files": ["docs/product/brainstorms/wishlist.md"]
     },
     "findings": [],
     "errors": []
   }
   ACS_EOF
   ```

   On failure keep whatever is true: status `failed`, remaining findings in
   `findings`, the brief in `states.files` if it was written, the reason in
   `summary`.

2. Run the post-hook:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/post-brainstorm.py" --result-file "<the result.json you just wrote>"
   ```

   It finalizes the step, concludes the run `step start` opened, and releases
   the `.lock`.

3. Report a compact summary: the topic, how many ideas each lens produced, the
   shortlist (id, title, riskiest assumption) and the uncommitted brief. Under
   /acs:ship, return ONLY the `<handoff>` XML as your final message: status,
   summary <=1KB, artifact refs, next-step.

## Completion report (normative)

Every terminal outcome of a direct invocation — completed, failed,
interrupted, or handed off — ends your final message with the standard block
(INTERNALS.md "Completion report"), rendered only AFTER the post-hook
succeeded. Same labels, same order, `none` where empty; under /acs:ship your
final message is the `<handoff>` XML instead:

```markdown
## /acs:brainstorm · <topic> · <mode> · <status>

- **Ticket**: none — a ticketless run; the brief is delivered by `/acs:create-pr`
- **Status**: <status> — <summary; `stop_reason` when interrupted>
- **Results**: `<brief>` — <n> ideas from <lenses>, shortlist `<ids>` (each with its riskiest assumption), left as an uncommitted change (`states.files`)
- **Findings**: <open findings / assumptions, or "none">
- **Artifacts**: <partition files; the uncommitted repo path>
- **Metrics**: iterations <n>/3 · ideators <n> · <wall time>
- **Next**: `/acs:create-prd` — it reads the brief and asks which shortlisted ideas become features; `/acs:create-pr "Brainstorm: <topic>"` to commit the brief for review; `/acs:brainstorm <brief>` again to refine it
```
