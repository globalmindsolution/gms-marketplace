# acs — Autonomous Coding Skills

`acs` is a Claude Code plugin that turns a raw request into merged code
through a complete, agentic software-delivery workflow: product definition
(PRD), architecture, ticketing, design (when the change warrants it), TDD
implementation with an automatic review loop, a conditional post-code test
gate, doc sync, pull request, and merge. Each skill spawns only the
subagents its own work needs — a surveyor and an author and a reviewer for the
PRD, a planner and a plan reviewer for the plan, implementers for the code,
several instances of one role at once wherever the work splits into disjoint
slices —
the pipeline's order is declared in `workflows/ship.yaml` (each skill's own
hooks check only the safety brakes listed under *How gating works*, never a
predecessor's position or a missing upstream artifact, so a skill is runnable
on its own and works from the requirements it was given — a ticket id,
documents, a prompt, or a mix; no skill requires a ticket), the human-facing
documents live in your repo one folder per phase — a feature's analysis
beside the PRD, design records under `lld/<feature>/`, plans and test cases
under `docs/development/<feature>/` — and all durable run state (the ticket
included) lives in a
gitignored `.acs/state-machine` folder inside your repo — so runs
are resumable, tickets can ship in parallel across git worktrees, and the
coordinator never depends on conversation history between steps.

## Requirements

On the machine running Claude Code, inside the consumer repo:

| Tool | Required | Used for |
|------|----------|----------|
| `git` | Yes | Branches, worktrees, repo identity |
| `python3` 3.9+ | Yes | All hooks and helper CLIs (stdlib only — no pip installs) |
| `gh` (authenticated) | Yes | Pull requests; ticket sync when `tracker.provider` is `github` |

## Install

From the `gms-marketplace` marketplace (this repository):

```text
claude plugin marketplace add globalmindsolution/gms-marketplace
claude plugin install acs@gms-marketplace
```

Or through the UI: run `/plugin` inside a Claude Code session, add the
marketplace `globalmindsolution/gms-marketplace`, then install `acs` from it.

On **omp** (Oh My Pi) the same marketplace works — see
[Oh My Pi](../README.md#oh-my-pi) for install commands and two known
degradations (hooks ungated, `CLAUDE_PLUGIN_ROOT` must be exported).

## Quick start

No setup is required: acs runs in any repo on its defaults. Tickets are
`ACS-1`, `ACS-2`, …, and the workspace is the gitignored `.acs/state-machine`
folder in the main checkout — there is no path to pick. Run `/acs:setup` only
to change a convention or install the CI gates:

```text
cd acme-shop
/acs:setup
  → conventions?      keep the defaults  (branch task/ACS-12-slug, commit "ACS-12 …", PR "Add wishlist support")
  → CI?               conventions + tests gates   (optional; branch protection offered after)
```

Setup writes only what differs from a default, to `.acs/settings.json`. Every
other setting — ticket prefix, tracker, models, merge strategy, coverage
target — has a working default; change one by editing that file.

Onboard an existing product (brownfield) — baseline the PRD and the
architecture doc set. Both run without a ticket and leave their documents as
uncommitted changes; `/acs:create-pr`, given a prompt, commits them and opens
one PR when you are ready ([ADR-0127](../../docs/architecture/adr/0127-only-create-pr-commits.md)):

```text
/acs:brainstorm            # optional: explore ideas, pick a shortlist
                           # → docs/product/brainstorms/<slug>.md, uncommitted
/acs:create-prd            # reverse-engineers a baseline PRD from code + docs
                           # → docs/product/prd.md + features/<slug>/prd.md, uncommitted
/acs:manage-roadmap        # schedules the features into versioned milestones
                           # → docs/product/roadmap.md, uncommitted
/acs:create-architecture   # reverse-engineers the HLD (C4 1–3, data model,
                           #   API landscape, deployment), all Mermaid
                           # → docs/architecture/hld/*.md, uncommitted
/acs:create-pr "Baseline the PRD and architecture"
                           # no ticket: previews one commit per doc set,
                           #   commits on a branch of its own, opens the PR
/acs:merge-pr --pr <n>     # after you review the PR yourself

/acs:audit-design          # any time after: where do the design docs and the
                           #   code disagree? read-only report, cited both ways
/acs:audit-security        # any time: secrets, insecure config, vulnerable
                           #   deps, OWASP weaknesses — adjudicated report only
```

(Greenfield is the same, except both skills *elicit* instead of
reverse-engineer. Scaffolding the repo skeleton is then ordinary ticket work:
`/acs:create-ticket "Scaffold the repository per the architecture docs"`,
then `/acs:ship` on that ticket. The CI gates and the e2e workflow/runner
templates come from `/acs:setup`. Principles, standards, quality and
operations docs are yours to write; the skills that read them find them where
they are.)

Then ship features. Every skill takes **requirements from any container** — a
ticket id, documents in the repo or attached from outside it (copied into the
run, never into the repo), a prompt, or a mix — and no skill requires a
ticket ([ADR-0128](../../docs/architecture/adr/0128-requirements-from-any-container.md)).
Analyse a PRD feature before cutting any ticket (Discovery), or ship straight
from a prompt:

```text
/acs:analyze-requirements bulk-export ~/Downloads/spec.pdf "also CSV"
                           # Discovery, no ticket: writes the feature's living
                           #   analysis, docs/product/features/bulk-export/analysis/
                           #   (README.md + one file per bounded context)
/acs:ship "Export orders as CSV" ~/Downloads/spec.pdf
                           # a prompt + a document: the run's requirements.md
                           #   holds both; its plan and test cases land in
                           #   docs/development/<feature>/<run-id>/
```

Or cut a ticket first, when the work needs one to track or sync:

```text
/acs:create-ticket Add wishlist support so customers can save products for later
                           # → ACS-5, typed and traced to the PRD
                           # the first ticket in a workspace partition
                           #   refuses with exit 2 and proposes a start
                           #   number from local evidence — confirm or
                           #   correct it with --seed-next <n> (see
                           #   Troubleshooting below), then re-run
/acs:create-tech-design ACS-5
                           # when you want a design (nothing asks for one):
                           #   tech-design.md, the hand-off the team reviews —
                           #   approve it with /acs:set-doc-status approved <feature>
/acs:create-api-contract ACS-5
                           # when the change adds or changes an interface:
                           #   docs/architecture/lld/<feature>/api/<interface>.md,
                           #   read by the plan (/acs:ship no longer runs it)
/acs:ship ACS-5            # drives the Development steps to the PR: every
                           #   step leaves its work uncommitted; /acs:create-pr
                           #   previews the commits (run docs, design docs,
                           #   per slice tests then code, doc updates, e2e
                           #   suites), commits once you confirm, and pushes
```

`/acs:ship` is a thin loop over `acs.py run next`: that command prints the
run's **derived** cursor — the first step in the resolved `workflows/ship.yaml`
(your `.acs/workflows/ship.yaml` when you ship one, else the plugin default)
that is not `completed`. Ship invokes that step, asks again, and repeats until
the list is done — always stopping before merge. Where the list declares a
**parallel group** (an entry that is itself a list — the default runs
`[create-e2e-tests, docs-sync]` as one), `run next` reports every unfinished
member in `due` and ship runs them side by side, spawning their subagents
together and asking you once for all of them. The cursor is never stored, so
it cannot disagree with the ledger it is read from. Print the file with
`acs.py workflow show` rather than assuming an order. After reviewing each PR yourself:

```text
/acs:merge-pr ACS-5        # readiness check → squash merge → delete branch →
                           #   ticket done (+ tracker sync) → partition archived
```

Every step is also invocable on its own (`/acs:create-ticket Fix flaky
checkout rounding`, then `/acs:analyze-requirements ACS-7`, `/acs:code ACS-7`, …).
A hand-run step is never refused for a predecessor's position in the workflow
or for a missing upstream artifact — its hook checks only the safety brakes
below, and the skill works from the ticket, prompt or document when an earlier
step's output is absent — so you can re-run one step, skip one you do not
need, or drive the whole thing yourself.
The ticket id argument is optional
when context is unambiguous: explicit argument → session context → branch
name.

## The 32 skills

The tables group the skills by phase — Discovery, Design, Development, Audit
or Utility ([ADR-0129](../../docs/architecture/adr/0129-discovery-design-development-regroup.md)). There is no registry file and no per-skill manifest: a skill is its
directory, and the surfaces that used to derive from a list (this table, the
set of nameable steps) read the skill directories instead, so adding a skill
is adding a directory. The order steps actually RUN in is declared
separately, in `workflows/ship.yaml`, which only keeps that order:
`acs.py workflow validate` checks that each step is a shipped skill and not a
leg, and that every loop goes back.

Not every skill is a command you run. Four **legs** — the delivery paths
behind `/acs:code`, listed in `acs_lib.skills.SKILL_LEGS` — keep their own
SKILL.md and stay Skill-invocable, but their only user-facing command is the
entry point they serve. That is an entry-point fold, not a collapse: nothing
about a leg's own run changed. The tables below show the entry points; the
legs get their own table under Development, and a leg's run reports under its
entry point.

**Gate** says what each skill's pre-hook checks before letting it start: the
subject resolves, and the *safety brakes* — the lock; the epic refusal;
`/acs:code`'s plan approval; `/acs:create-pr`'s failed review;
`/acs:merge-pr`'s recorded PR
reference. No gate refuses a skill because an upstream artifact is missing
(the skill falls back to the run's subject) or for a *predecessor's position*
in the workflow — run a step out of the declared order and the pre-hook prints
a one-line advisory on stderr and the skill runs anyway. `/acs:merge-pr`'s brake does read whether the step that
recorded the PR reference completed — an artifact, not a position.

### Discovery — what to build

The PRD, and a feature's analysis before any ticket is cut. A ticket is not a
phase: it is one container of requirements, made with `/acs:create-ticket`
(Utility) when the work needs one, and broken into PR-sized children with
`/acs:breakdown-ticket` when it is too large for one
([ADR-0129](../../docs/architecture/adr/0129-discovery-design-development-regroup.md),
[ADR-0138](../../docs/architecture/adr/0138-breakdown-ticket-and-typed-ticket-authors.md)).

| Skill | Gate | What it does |
|-------|----------------------|--------------|
| `/acs:brainstorm` | Settings exist | Explores product or feature ideas before the PRD: one read-only ideator per lens (users, solutions, technical, risks — or the lenses you name) diverges in parallel, you pick the shortlist in one grouped question, an author writes the brief and a reviewer judges it beside `brainstorm_check.py`'s floor. The brief — `<prd_dir>/brainstorms/<slug>.md`, unversioned — gives each shortlisted idea its who, problem, value hypothesis, riskiest assumption and cheapest test, and proposes how it could enter the PRD; `/acs:create-prd` finds it on its own and asks before carrying anything in ([ADR-0152](../../docs/architecture/adr/0152-brainstorm-before-the-prd.md)). Ticketless; the brief stays uncommitted for `/acs:create-pr`. |
| `/acs:create-prd` | Settings exist | Elicits (greenfield) or reverse-engineers (brownfield) the PRD doc set — the repo's own, else `docs/product/`: the hub `prd.md` and one PRD per feature, each versioned (`proposed` when new, the version bumped on each change — approve them with `/acs:set-doc-status`); runs without a ticket and leaves the documents uncommitted, listed in `states.files`, for `/acs:create-pr "<prompt>"`. The roadmap is `/acs:manage-roadmap`'s. |
| `/acs:manage-roadmap` | Settings exist | Plans, amends and re-plans `roadmap.md` beside the PRD — milestones each with its release version, the feature PRDs it delivers and the epics behind it, and the Release versions table — through a surveyor, an author and a reviewer, with `roadmap_check.py` as its floor; `status` refreshes each milestone's delivery status, derived from its tickets by `acs.py roadmap status` and never asserted, without a new version ([ADR-0145](../../docs/architecture/adr/0145-roadmap-is-its-own-skill.md)). Ticketless; the roadmap stays uncommitted for `/acs:create-pr`. |
| `/acs:analyze-requirements` | Subject resolves (a ticket, documents, a prompt or a mix); not an epic ticket | Reads the run's requirements, the product docs and the codebase and writes an `analysis/` folder ([ADR-0133](../../docs/architecture/adr/0133-analysis-is-a-folder-by-bounded-context.md)): a `README.md` with the scope, refined acceptance criteria (recorded with `acs.py requirements refine`), cross-cutting risks, questions and assumptions, and a table of contexts — an interface change is named in its next steps as work for `/acs:create-api-contract` — plus one file per bounded context with its impact map, rules, risks, open questions and API notes. Run on its own with no ticket — a PRD feature, a prompt, an attached spec — it writes the feature's living analysis to `<prd_dir>/features/<feature>/analysis/` (proposing the PRD's feature slugs when the feature is not named); as `/acs:ship`'s first step, or on a ticket, it writes `docs/development/<feature>/<id>/analysis/`, starting from the feature's analysis ([ADR-0128](../../docs/architecture/adr/0128-requirements-from-any-container.md)). |

### Design — how to build it

The high-level design, the living low-level design per feature, and each
change's design records (`lld/<feature>/<ticket-id or run-id>/`). None of these
is a `ship.yaml` step: they run before the plan.

| Skill | Gate | What it does |
|-------|----------------------|--------------|
| `/acs:create-architecture` | Settings exist | Works from the PRD when there is one; without one, from the run's subject (a document in its arguments, else your focus notes plus the codebase), confirming goals, NFRs and constraints through the clarification ledger. Writes the high-level design only — `hld/` overview, tech stack and cross-cutting conventions plus the HLD types enabled at `/acs:setup` (C4 levels 1–3, conceptual data model, API landscape, deployment, project structure; opt-in data-flow and capability maps) — in the repo's architecture set, else `docs/architecture/`, all Mermaid; never `lld/`; runs without a ticket and leaves the documents uncommitted for `/acs:create-pr "<prompt>"`. When an HLD already exists, a gap analyst per code area runs beside the survey: undocumented code is documented as built, designed-but-unbuilt elements stay and are marked planned, and drifted ones are asked, never silently resolved. Every HLD file carries version front matter (`status`, `version`, `tickets`) set through `acs.py design` ([ADR-0122](../../docs/architecture/adr/0122-design-versions-and-gap-detection.md)). |
| `/acs:create-api-contract` | Settings exist | Takes a ticket (an epic included), a feature slug, a prompt or documents — no plan needed — and designs the feature's interfaces: one living file per interface (a REST resource, a CLI command group, an event topic, a gRPC service) under `lld/<feature>/api/`, versioned through `acs.py design`, each endpoint, command or message with its shapes, error codes, compatibility notes and examples traced to an acceptance criterion, plus the run's `api-contract.md` record in `lld/<feature>/<id>/` linking each file at its version. A gap analyst compares the existing `api/` documents with the code beside the survey. Documents only: the repo's OpenAPI, JSON Schema, proto or AsyncAPI files are made by `/acs:code` from plan items, never here; the files stay as local uncommitted changes listed in `states.files` ([ADR-0134](../../docs/architecture/adr/0134-api-contract-is-a-design-document.md)). |
| `/acs:create-data-design` | Settings exist | Takes a ticket, a feature slug, a prompt or documents — no ticket needed — and writes the feature's data low-level design under `lld/<feature>/data/` — the logical ERD and the physical schema with a migration *outline*, for the enabled `design.lld_types` only; documents only, never migration code; never branches, commits or opens a PR — the files stay as uncommitted changes, listed in `states.files`, for `/acs:create-pr` ([ADR-0126](../../docs/architecture/adr/0126-lld-data-design-and-flows.md)). |
| `/acs:create-flows` | Settings exist | Takes a ticket, a feature slug, a prompt or documents and writes the feature's behaviour low-level design under `lld/<feature>/flows/` — one file per flow (sequence, and activity where it branches) and one per entity state machine — plus `components/` when enabled; parallel writers per flow group, an integration pass only on a reported seam; documents only, left as local uncommitted changes listed in `states.files` ([ADR-0126](../../docs/architecture/adr/0126-lld-data-design-and-flows.md)). |
| `/acs:create-tech-design` | Requirements to design from — a ticket of any type, a prompt, documents or a current run; no design flag is read ([ADR-0139](../../docs/architecture/adr/0139-tickets-carry-no-design-flag.md)) | Run it when you want a design. Weighs options with you and writes `tech-design.md` to `lld/<feature>/<id>/` — the hand-off the team reviews before implementation: the decision and options, the HLD views the change touches, snapshots of the feature's API, data, flows and components documents linked at their versions, NFRs, risks and open questions. It opens `proposed`; approve it with `/acs:set-doc-status approved <feature>`, then `/acs:create-impl-plan`, which reports its status. The plan, the code, the test cases and the review read it when it exists — the ticket's own, else its parent epic's — and go on without one when it does not; an older `design.md` is still read ([ADR-0135](../../docs/architecture/adr/0135-create-tech-design.md)). |

### Development — build, review and land one change

What `/acs:ship` drives — `/acs:analyze-requirements` first (listed under
Discovery), then plan, test cases, code, review, e2e suites and docs, ending
at the PR — plus `/acs:merge-pr`. The plan and test cases (and a Development
run's analysis) go to `docs/development/<feature>/<ticket-id or run-id>/`.

| Skill | Gate | What it does |
|-------|----------------------|--------------|
| `/acs:ship` | — (each step keeps its own gate) | **Takes a ticket id, documents, a prompt or a mix** — the arguments go to the first step whatever the subject. Thin loop over `acs.py run next` — the run's derived cursor, the first step in `ship.yaml` order that is not completed. Invokes that step (every member at once when the cursor sits in a parallel group), then asks again, until the list is done. Never merges. |
| `/acs:create-impl-plan` | Subject resolves; not an epic | The plan phase carved out of `/acs:code`: a planner surveys and drafts (the former planner charter), the spec fold, the executor file map, and plan approval, and a plan reviewer judges the draft, ending in an approved `plan.md` in `docs/development/<feature>/<id>/`. Reads the analysis (its `README.md` first, then the contexts it needs), `tech-design.md` (or an older `design.md`) — stating its status in its report, a warning when it is not approved — and the approved API contract (`api-contract.md` and the feature's `lld/<feature>/api/`) when present, else works from the run's requirements; when the repo keeps machine-readable contract files it plans the items that create or update them from the contract. |
| `/acs:create-test-docs` | Subject resolves | Writes `test-cases.md` to `docs/development/<feature>/<id>/` — `TC-n` cases typed unit/integration/e2e, each traced to an acceptance criterion, with preconditions, steps, expected result and target suite. Every AC must be covered by at least one case. |
| `/acs:code` | Subject resolves; not an epic | Dispatches to the delivery-path leg the plan recorded (ADR-0095). TDD implementation in the working tree, left uncommitted, writing tests from `test-cases.md` when present. **Targeted tests only** — it has no verifier and never runs the full suite. |
| `/acs:review-code` | Subject resolves; a changeset exists | The changeset review: five read-only lenses in parallel, one fresh-context adjudicator per candidate finding prompted to refute it, then a final gate running build, lint, the full unit suite and coverage. Writes `verdict.json`; on blocking findings `/acs:code` reads it and fixes them. |
| `/acs:docs-sync` | Subject resolves (run + free lock) | Independently re-derives doc impact from the diff, `/code`'s `result.json`, and `/acs:review-code`'s verdict; leaves the doc updates uncommitted beside the run's other changes — `/acs:create-pr` commits them as their own commit in the run's PR, not a separate PR. Keeps each run feature's `lld/<feature>/` documents current: a gap analyst per feature compares them with the code, a `proposed` document is updated and bumped, drift from an `approved` one is asked about (update and re-approve, or keep the document and fix the code), and a document whose code now fully matches is moved `approved → implemented` ([ADR-0137](../../docs/architecture/adr/0137-docs-sync-keeps-the-feature-lld-current.md)). |
| `/acs:create-e2e-tests` | Subject resolves; not an epic (the skill itself asks for a suite when none is configured, and owes nothing when there is no e2e case) | Writes the run's e2e suites at the repo's configured e2e location, covering the e2e-typed rows of `test-cases.md`, left uncommitted for `/acs:create-pr`. |
| `/acs:run-e2e-tests` | Nothing owed (an evidenced no-op) when the plan declares no e2e impact | Runs this product's configured test suites (all, or a `--suite`-selected subset), captures pass/fail results to an auditable run artifact, and on failure triages/drives a closed regression-ticket loop. It is a step of `ship.yaml` and a standing command, on one protocol. |
| `/acs:create-pr` | Brake: refuses a run whose `/acs:review-code` step left `verifier_passed != true` | The only skill that branches, commits and pushes ([ADR-0127](../../docs/architecture/adr/0127-only-create-pr-commits.md)): splits the working-tree changes into small commits (run docs, design docs, per plan slice its tests then its code, doc updates, e2e suites), shows the split as a preview you confirm, commits on the ticket branch, pushes, and opens the PR (`ACS` label) against the default branch. Changed files no step recorded are left out and listed. It takes a ticket id or a prompt (none: this checkout's current run); with a prompt and no current run it groups every uncommitted change by layer — documents by doc set, then tests, then code. The review brake applies only when the run has a code step. |
| `/acs:merge-pr` | Brake: a completed run recorded a PR reference | Readiness check (CI, approvals, conflicts, protections), merge per `merge_strategy`, delete branch, mark ticket done, archive the partition, then `acs.py tracker refresh --pending` (best-effort) so the documents the merge landed become links in synced tickets' `## References` (ADR-0140). Also `/acs:merge-pr --pr <n>` (or `#n` / PR URL) to land a legitimate non-ticket **`acs-exempt`** PR — same readiness + cleanup, no ticket/partition/tracker. |

#### Internal legs — not commands you run

The legs are one table in the plugin's code, `acs_lib.skills.SKILL_LEGS`;
nothing in a leg's own directory marks it. Each keeps its SKILL.md and its
entry point invokes it as a genuine Skill-tool call; each says in its
description that it is an internal leg, so use the entry point instead.

| Leg | Entry point | Gate | What it does |
|-----|-------------|----------------------|--------------|
| `code-trivial` | `/acs:code` | Subject resolves; not an epic | The `trivial` delivery path: one implementer, the plan's own test strategy as the test contract, no plan approval. |
| `code-small` | `/acs:code` | Subject resolves; not an epic | The `small` delivery path: one implementer (rarely two), `test-cases.md` as the test contract, no plan approval. |
| `code-standard` | `/acs:code` | Subject resolves; not an epic; the plan's approval matches the plan on disk | The `standard` delivery path: one implementer per disjoint file-map partition, `test-cases.md` as the test contract, plan approval enforced. |
| `code-complex` | `/acs:code` | Subject resolves; not an epic; the plan's approval matches the plan on disk | The `complex` delivery path: one implementer per partition **plus an integration implementer** over the seams between them, plan approval enforced. |

**The four `code` legs are delivery paths (ADR-0095), not modes a user picks.**
`/acs:create-impl-plan` judges the path ONCE, from the plan's own scope, and
records it in the plan's `## Contract` block; `/acs:code` reads it with
`acs.py plan path` and dispatches to the recorded leg. They own no agents
and no hook scripts: each starts
`acs.py step start --step code`, passes `code`'s gate, spawns
`acs:code-implementer` and finishes through `post-code.py`,
so everything they write on disk is `code`'s. The protocol they share lives in
`skills/code/references/`; each leg's SKILL.md carries only what makes its path
different.

### Audit — measure the repo against a standard, and report

An audit is **read-only** and runs **without a ticket**, at any point in a
product's life: it reads the repository against a standard — the design, or
security practice — and writes a report to the workspace; what to do about it
is yours to decide through the Design and Development skills
([ADR-0123](../../docs/architecture/adr/0123-audit-phase-and-audit-security.md)).
Each report is written from a template (`templates/<skill>-report.md`, or your
`.acs/templates/` copy), and the post-hook refuses a completed audit whose
report breaks it and derives the counts it records from the report itself.

| Skill | Gate | What it does |
|-------|----------------------|--------------|
| `/acs:audit-design` | Settings exist; no ticket — `acs step start` opens the audit's own run | Read-only: compares the architecture set — the HLD and every `lld/<feature>/`, or one feature's — with the code and reports every gap, cited on both sides: unimplemented (designed, not built; *planned* when its document is still `proposed`/`approved`), undocumented (built, not designed) or drifted (both, disagreeing), plus any document with no version front matter. Writes `report.md` from `templates/audit-design-report.md`. Never edits a document or the code; offers to ticket the gap groups you pick ([ADR-0122](../../docs/architecture/adr/0122-design-versions-and-gap-detection.md)). |
| `/acs:audit-security` | Settings exist; no ticket — `acs step start` opens the audit's own run | Read-only, report-only security audit: one auditor per category in parallel — `code` (OWASP Top 10 weakness classes with their CWE, one per code area), `secrets-config` (hard-coded credentials, insecure configuration, CI), `dependencies` (only through the scanners the repo already has installed; never installs one, never names a CVE from memory) and `threat-model` (the code against `hld/data-flow.md` and `hld/cross-cutting.md`, when the architecture set has them) — then one fresh-context adjudicator per candidate, prompted to refute it. Writes a severity-ranked `report.md` from `templates/audit-security-report.md`: each confirmed finding with CWE, `file:line`, evidence, exploit scenario, fix guidance and `resolved_when`. A category it could not examine is reported as uncovered, never clean; a secret's value never appears. Files no ticket and emits no SARIF. |

### Utility — setup, releases, handoff, tickets and document status

| Skill | Gate | What it does |
|-------|----------------------|--------------|
| `/acs:setup` | — (optional; no skill needs it first) | Sets the ticket prefix and installs the CI gates: the optional ticket-link check (every PR names its ticket), tests and e2e; can scaffold the `models` block and write `.claude/launch.json`, the Desktop app's preview-server config. Writes `.acs/settings.json` (never a value equal to its default); every other setting is edited by hand. Re-runs update in place. |
| `/acs:update` | — (utility, user-invoked only) | Upgrade assistant: installed-vs-latest version check, CHANGELOG delta with breaking-change callouts, marketplace refresh, post-update migration checks (settings, a leftover acs status line). Reloading stays your action. |
| `/acs:release` | — (unhooked) | Assembles/verifies the CHANGELOG section for a release version from the merged-ticket archive, bumps version-location files, dates the section, and opens an exempt `release/*` PR for a mandatory human merge. Fails fast if no `release` block is configured. |
| `/acs:handoff` | — (utility) | Hands a ticket in mid-flight to a teammate on another machine. `/acs:handoff <ID>` asks one question — your note (done, in flight, next, decisions), each outside-repo attachment (include or skip) and the push — then sends the ticket's resume set (the uncommitted work, the run and its steps' state, results and verdicts) as one commit to the hidden ref `refs/acs/handoff/<ID>`; your own work, run and lock stay as they are. `/acs:handoff receive <ID>`, from a clean tree, applies the work with a three-way merge, restores the run, deletes the ref and prints the command to continue; `/acs:handoff list` shows what is waiting. Anyone who can read the remote can fetch the ref. Handing a finished phase to the next team needs no handoff: `/acs:set-doc-status`, then `/acs:create-pr` ([ADR-0131](../../docs/architecture/adr/0131-ticket-handoff-between-members.md)). |
| `/acs:create-ticket` | Settings exist | Turns a prompt, documents or an imported remote key into ONE typed ticket — `epic`, `story`, `task` or `bug` — with PRD tracing, `features` and optional GitHub Projects sync; a ticket carries no design flag ([ADR-0139](../../docs/architecture/adr/0139-tickets-carry-no-design-flag.md)). The coordinator sizes the request and picks the type, asks every question in one grouped ask, then spawns one author for that type (epic: problem, scope, success metrics and a breakdown outline; story: user value and Given/When/Then criteria; task: technical outcome and a done-when list; bug: reproduction steps, expected vs actual, environment, `severity` and a regression-test criterion) and a reviewer, at most two rounds, before you confirm the draft. An epic's run ends pointing at `/acs:create-tech-design` (when you want a design) and `/acs:breakdown-ticket`; `--fan-out` and `split` now refuse and name it ([ADR-0138](../../docs/architecture/adr/0138-breakdown-ticket-and-typed-ticket-authors.md)). Every ticket has a `## References` section listing the documents the repo holds for its features — PRD section, living analysis, HLD views, living LLD, tech designs and API contracts, development documents — linked to your default branch on the remote, a document not there yet marked pending; the confirmation shows the list and tracker sync puts it in the issue ([ADR-0140](../../docs/architecture/adr/0140-tickets-link-their-documents.md)). |
| `/acs:breakdown-ticket` | A ticket resolves (argument, session or branch); not `done`, archived or a `bug` | Breaks an epic, or a story or task too large for one PR, into PR-sized children. Reads the ticket's requirements, the feature analysis, the tech design and any oversize-split signal from the plan; proposes every child — title, type (`story`, `task` or `bug`), acceptance criteria, the parent's `features` unless narrowed, a size — in one confirmation; mints them with `new-ticket.py --parent`, stores each child's references, writes each child's issue body and syncs them to the tracker, then refreshes the epic's issue (ADR-0140). A split story or task becomes an epic that keeps its id. Warns, never blocks, when the epic's tech design is not `approved`. Runs inline, no subagent ([ADR-0138](../../docs/architecture/adr/0138-breakdown-ticket-and-typed-ticket-authors.md)). |
| `/acs:set-doc-status` | — (unhooked) | Approves, or otherwise moves the status of, the versioned Discovery and Design documents — the PRD, the roadmap, feature analyses, the HLD, each feature's LLD and each change's `tech-design.md`. Lists them by phase and feature (`acs.py design list`), lets you pick whole features, design areas or single documents in one ask, offers only the legal moves, then runs one all-or-nothing `acs.py design status --set` that records who moved them, when and why (`status_by`, `status_at`, `status_reason`). The move to `implemented` is normally `/acs:docs-sync`'s, once the code matches. Commits nothing: it lists the changed files for `/acs:create-pr` ([ADR-0130](../../docs/architecture/adr/0130-prd-versions-and-set-doc-status.md)). Also `/acs:set-doc-status approved wishlist`. |

## How gating works

- **Order lives in `workflows/ship.yaml`; the hooks keep the brakes.**
  A `PreToolUse` hook on the `Skill` tool (`dispatch.py pre`) runs the named
  skill's gate in-process. Exit 2 blocks the skill before any of its
  instructions run; stderr names the brake that fired. No gate refuses a skill
  because an upstream artifact is missing — the skill falls back to the run's
  subject — or for a *predecessor's position* in the workflow, so every skill
  is runnable on its own. The one refusal that names a
  predecessor's completion is `/acs:merge-pr`'s subject brake, which asks
  whether the step that recorded the PR reference completed — an artifact, not
  a position.
- **Out-of-order runs get one advisory line, not a refusal.** When a hooked
  skill runs before a step that precedes it in the resolved workflow has
  completed, the pre-hook prints exactly one line on stderr —
  `acs: review-code normally follows code in ship.yaml; the cursor for SHOP-12
  is code` — and exits 0. A member of a parallel group that is due alongside
  another member is not out of order and gets no line. Set `workflow.advisories: false` to silence it.
- **The brakes that survive are facts, not order.** `/acs:code` refuses a
  standard or complex run whose plan approval is missing or is for a different
  revision of the plan on disk; `/acs:create-pr` refuses a run whose recorded
  `/acs:review-code` step did not pass; and `/acs:merge-pr`
  refuses without a PR reference recorded by a completed run. An epic id is
  refused by the steps that would work it as one ticket, and every hooked
  skill refuses while another session holds the ticket's `.lock`.
- **Post-hooks close the loop without trusting the model.** Each skill's
  coordinator must call `post-<skill>.py --result-file …` as its mandatory
  final step; that is the only thing that flips the run to `completed`. Skill
  start has already recorded the step `in_progress`, and the cursor `acs.py run
  next` derives is the first step that is not `completed` — so a skipped
  post-hook leaves the step un-completed and the pipeline re-offers it, never
  skips past it.
- **A `SessionEnd` safety net** (`dispatch.py session-end`) finalizes any
  run this checkout left `in_progress` as `interrupted` and releases its
  lock, so abnormal endings still write state.

## Where things live

Durable state is split in two: the **documents a human reads or reviews** are
committed in your repo, one folder per phase, and the **run ledger** — and the
ticket itself — stays in the gitignored workspace (and your tracker)
([ADR-0128](../../docs/architecture/adr/0128-requirements-from-any-container.md)).
Skills and agents write those state files through `acs.py write`, never
Claude Code's `Write` tool, so a session in a Claude Code worktree — refused
`Write` on the main checkout, where the workspace is — can record its steps
([ADR-0136](../../docs/architecture/adr/0136-state-is-written-through-acs-write.md)).
Under the Bash sandbox, accept the `sandbox.filesystem.allowWrite` rule
`/acs:setup` offers for the workspace's absolute path; it goes to the main
checkout's `.claude/settings.local.json`.

```text
<repo>/docs/product/features/<feature>/analysis/         # Discovery: the feature's living analysis (a folder)
<repo>/docs/architecture/lld/<feature>/<id>/              # Design: tech-design.md  api-contract.md (per-run records)
<repo>/docs/architecture/lld/<feature>/api/               # Design: the living interface docs, one per interface
<repo>/docs/development/<feature>/<id>/                   # Development: analysis/  plan.md  test-cases.md
                                                          #   <id> = the ticket id, else the run id
<repo>/docs/tickets/<ticket-id>/                          # LEGACY: still read, never written

<workspace>/<repo-id>/                  # repo-id from git remote: owner-name
  tickets-index.json  runs-index.json  counters.json
  sessions/<checkout-id>/               # one directory per worktree
    pointer.json                        # the run and step this checkout is on
  <ticket-id>/                          # the ticket: ticket.json, clarifications.json
  archive/<run-id>/                     # moved here by post-merge-pr
  runs/<run-id>/                        # the run id is derived from the subject
    run.json                            # THE RUN MACHINE (subject + subject.sources)
    subject/sources.json                # every source; attached documents copied beside it
    requirements.md                     # generated from the sources: what every step reads
    clarifications.json                 # a ticketless run's ledger (a ticket's is in its partition)
    lock.json  lock-events.jsonl  agents/  handoff-context.md
    steps/<skill>/
      state.json                        # THE STEP MACHINE
      result.json                       # the post-hook's input
      plan.md  api-contract.md  test-cases.md  …   # the CURRENT artifacts
      iter-<n>/                         # the audit trail: one dir per iteration
```

The phase folders sit where your repo keeps its PRD and architecture set
(`docs/product/` and `docs/architecture/` by default), and the Development
folder in an existing `docs/development/`, else that default.

**An analysis is a folder, split by bounded context** ([ADR-0133](../../docs/architecture/adr/0133-analysis-is-a-folder-by-bounded-context.md)).
Open `analysis/` and the forge renders its `README.md`: the scope and summary,
the refined acceptance criteria, the cross-cutting risks and decisions, the
open questions, the verdict, and a table of the contexts the change touches.
Each context — `order-checkout.md`, `payment-refunds.md`, named in plain
words — has its own file: its impact map with `file:line` citations, its rules
and edge cases, risks, open questions and API notes. Even a one-context change
gets a folder. Later skills read the README first and then only the contexts
they need; an `analysis.md` written before this change is still read.

```text
docs/development/checkout/SHOP-12/analysis/
  README.md            # scope, AC-n, cross-cutting risks, questions, verdict, contexts table
  order-checkout.md    # impact map, rules and edge cases, risks, open questions, API notes
  payment-refunds.md
```

**Shared or kept local — your choice, asked once** ([ADR-0132](../../docs/architecture/adr/0132-share-or-keep-run-documents-local.md)). A run's own
documents (a Development `analysis/` folder, `plan.md`, `test-cases.md`,
`tech-design.md`, `api-contract.md`) go to those folders only when you share them.
Kept local, they stay in the run's `steps/<skill>/` folder: the later steps
still read them, `/acs:handoff` carries them, and they never reach the repo or
`/acs:create-pr`'s commits. The first skill that writes one asks — share or
keep local, saved for you (`.acs/settings.local.json`) or for the team
(`.acs/settings.json`) as `docs.share_run_documents` — and later runs follow
the answer silently, naming it in their report. The PRD, roadmap, HLD, LLD
and a feature's living analysis are always shared. And acs never creates a
docs folder you have not agreed to: when a folder resolves only to its
built-in default (no `docs.*_dir` setting, nothing found), the first skill
that would write there asks — the proposed folder, another path (saved as
`docs.<kind>_dir`), or keep documents local. `acs.py docs where --doc <name>`
shows where a document goes and what is still to be asked; `acs.py docs
decide` records the answers.

**A ticket links its documents** ([ADR-0140](../../docs/architecture/adr/0140-tickets-link-their-documents.md)).
Because these folders are a fixed layout, acs finds every document that exists
for a ticket's features without asking: the PRD feature section, the living
analysis, the HLD views that name the feature, the living LLD, the ticket's
and its epic's tech design and API contract, and the ticket's own analysis,
plan and test cases. Each skill run on the ticket gets the list as
`context.references` (and in `requirements.md`), so it reads them instead of
searching. The ticket's `## References` section in your tracker links each one
on your default branch (`https://<host>/<owner>/<repo>/blob/<default>/<path>`);
a document not merged yet is listed as pending, and `/acs:merge-pr` runs
`acs.py tracker refresh --pending` to turn it into a link. `acs.py ticket
references --ticket <ID>` prints the list.

Two machines, not one. `run.json` records the run — its workflow, its subject,
its position in the loop; `steps/<skill>/state.json` records that step's own
invocations. Keeping them apart is what lets a skill the workflow never names
(`/acs:create-tech-design`, say) hold step state without taking a position in any
run.

A ticket's status is DERIVED from the ledger (`open` → `in_progress` →
`in_review` → `done`), never stored. `acs.py requirements show` prints a run's
requirements — its sources, acceptance criteria, features and feature — and
`acs.py artifacts show [--run R | --ticket ID]` where each of its documents
resolved: its phase folder, the run's step folder when run documents are
kept local, or an older ticket's `docs/tickets/<ID>/`, which is still read
when a phase folder has no such file.

Subagents may not write the run's Development or Design folder, or the legacy
`docs/tickets/` tree — they are control inputs the file-map guard denies, like
the guard's own records.

Inspect progress anytime: `tickets-index.json` for status across tickets,
`runs-index.json` for every run, `acs.py run show` for where a run stands,
and `acs.py run next` for what runs next.

## Configuration

No settings file is required. `/acs:setup` writes the conventions; everything
else is edited by hand and validated against
[schemas/settings.schema.json](schemas/settings.schema.json). Resolved per key
as `settings.local.json` → project `settings.json` → `~/.acs/settings.json`,
over the built-in defaults. The most-used keys:

| Key | Default | Purpose |
|-----|---------|---------|
| `ticket_prefix` | `"ACS"` | Ticket id prefix (`ACS` → `ACS-123`); optional — set your own by hand (`SHOP` → `SHOP-123`) |
| `tests` | `{ "coverage": 90 }` | `{coverage?, unit?, e2e?, <name>?}`: `coverage` is the `/acs:code` TDD coverage target (hard fail if missed) and the CI tests-gate floor; `unit` is the CI tests-gate suite (`{command, setup?}`); `e2e` and every other key are named suites (`{command, setup?, teardown?}`) |
| `merge_strategy` | `"squash"` | `/acs:merge-pr`: `squash` \| `merge` \| `rebase` |
| `models` | inherit | Model + reasoning effort per subagent, `models.<skill>.<role> = {model, effort}` (a model alias or id, an effort `low`…`max`, or `inherit`). Written in full by `acs.py settings scaffold --write`; `acs step start` turns each entry that sets a value into a `.claude/agents/acs-<skill>-<role>.md` copy and spawns that. An absent skill, role or field inherits the parent session |
| `tracker` | `{ "provider": "local" }` | Ticket backend: `local` or `github` (Projects v2); `gh` is the only transport |
| `docs` | unset | Answers, not configuration ([ADR-0132](../../docs/architecture/adr/0132-share-or-keep-run-documents-local.md)): `share_run_documents` (`true` shared, `false` kept local; asked once, saved for you or for the team) and `prd_dir`, `architecture_dir`, `development_dir` (a repo-relative folder, saved when you confirm one discovery could not find) |

No key has to locate a document: acs finds the repo's documents through
`CLAUDE.md` and the repo itself, creates a missing one at the `docs/`
conventions (`docs/product/`, `docs/architecture/`, `docs/architecture/adr/`,
…), and files a run's documents one folder per phase (ADR-0128) — asking you
first before it creates a phase folder, and recording your answer under
`docs` (ADR-0132). No key locates the workspace: it is always
`.acs/state-machine` in the main checkout.

Full reference: [docs/requirements/functional/configuration.md](../../docs/requirements/functional/configuration.md)
(all keys, placeholder vocabulary, description templates, tracker mapping)
and the machine-readable
[schemas/settings.schema.json](schemas/settings.schema.json).

## Migrating old settings

The settings shape changed (`test_coverage_percent`, `suites` and the top-level `e2e` moved under `tests`; Jira support was removed). `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/acs.py" settings migrate` shows what it would rewrite (a dry run); add `--write` to rewrite every existing settings file to the new shape. Until a settings file is migrated every acs skill refuses to start, with a message naming the offending keys and this command. `/acs:update` runs it as its post-update settings step.

## Migrating an existing external workspace

If this repo's state still lives in an external workspace outside the repo
(from before the in-repo workspace shipped), acs no longer reads it — the
workspace is always `.acs/state-machine` in the main checkout (ADR-0102) — so
move it across once:

```text
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/migrate_workspace.py" \
  --from <old-workspace-root> --to <repo>/.acs/state-machine \
  --repo-root <repo-root>
```

The migrator preflights (refuses if a `.lock` is held or a run is
`in_progress`), copies the repo's partition tree, verifies the copy, then
removes the old tree; it is idempotent, so it is safe to re-run if
interrupted. Add `--dry-run` to preview without writing. The old
`workspace_path` key left in `.acs/settings.local.json` is ignored and can be
deleted.

## Troubleshooting

- **"no plan for this run; working from the ticket" (skill runs anyway).**
  A skill whose usual input is missing does not refuse: it works from the
  ticket, prompt or document and says so in its report. Run the producing
  step first (here `/acs:create-impl-plan SHOP-123`) when you want its output
  used.
- **"acs: docs-sync normally follows review-code in ship.yaml …" (skill runs
  anyway).** That is the out-of-order ADVISORY, not a refusal — one stderr line,
  exit 0. It means the step you invoked is ahead of the run's cursor in the
  resolved workflow; ignore it when that is deliberate, or run the named step first.
  `workflow.advisories: false` silences it.
- **"/acs:review-code ran for this run and did not pass".** A brake, not an
  order check: `/acs:create-pr` refuses while the run's review has blocking
  findings. Fix them with `/acs:code SHOP-123` and re-run
  `/acs:review-code SHOP-123` until it passes.
- **"blocked — … has never allocated a ticket id" (first ticket in a new
  repo or a fresh clone).** The first allocation for a `(repo_id, prefix)`
  partition refuses with exit 2 instead of restarting the sequence at 1. The
  message proposes a start number from local evidence (a *floor*, not the
  truth — your tracker may hold higher ids) — confirm or correct it by
  re-running the same command with `--seed-next <n>` added (e.g.
  `/acs:create-ticket`'s Start, or `new-ticket.py --seed-next <n>`
  directly). An already-populated workspace (every existing repo) is
  already treated as reconciled and never sees this.
- **"another session holds the lock."** Each ticket partition has a `.lock`
  owned by one session. If the other session is live (e.g. a parallel
  worktree), finish or pause there. If it crashed, ending that session
  normally releases the lock via the `SessionEnd` hook; after a hard kill
  the lock is stale — verify the owning process is gone, then delete
  `<workspace>/<repo>/<ticket-id>/.lock` and re-run the skill.
- **Crash or interruption mid-skill.** The run entry stays `in_progress`
  (or is finalized `interrupted`), so the workflow walk simply offers that step
  again. Re-run the same skill (or `/acs:ship <ticket-id>`) — the
  coordinator sees the unfinished run and *reconciles* recorded state
  against reality (e.g. re-runs tests for specs marked implemented) before
  continuing. The per-iteration artifacts under `steps/<skill>/iter-<n>/` mean
  at most the in-flight iteration is lost.
- **Corrupt or missing state files.** Treated as *not completed* — and since
  the cursor is derived as the first step that is not `completed`, `acs.py run
  next` re-offers it rather than letting a half-recorded step count as done.
  Re-run that skill for the ticket to regenerate its state.
- **Long session running out of context.** The running skill pauses itself:
  it flushes in-flight work and decisions to the run, marks the in-flight step
  `interrupted` with a `stop_reason` of `context_pressure`, releases the lock,
  and prints the exact command (e.g. `/acs:code SHOP-123`) to continue in a
  fresh session. To stop deliberately, just stop and re-run that command later.
  `/acs:handoff` is for passing a ticket to a teammate, not for this.

## For contributors

The binding implementation contract — skill lifecycle, helper CLIs (`acs.py`,
`new-ticket.py`, `handoff.py` — the session pause, `plan-approval.py`), result-document shape,
canonical `states` keys, the JSON Schemas, and subagent conventions — lives in
[docs/INTERNALS.md](docs/INTERNALS.md). The
business requirements live in the repo's
[docs/](../../docs/README.md) folder.
