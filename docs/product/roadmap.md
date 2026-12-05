# Roadmap — GMS Marketplace

> Milestones map to intended epics; each epic fans out into child tickets that
> ship through the pipeline. Maintained alongside the PRD via `/acs:create-prd`.

Each plugin has its own milestone track. M1/M2/M3 below are the **acs plugin**
track (v0.2.0 shipped; **v0.3.0 through v0.3.4 shipped** — complexity-adaptive delivery landed in the v0.3.x line, and the **v0.3.4** interim release shipped the `/acs:setup` init-prompt configuration-completeness slice (part of G21); the **v0.3.5–v0.3.7** fast-follows (M2.6) deliver complete tracker & PR metadata sync (G22) plus dynamic (mid-flight) lane correctness (G25), with **v0.3.5–v0.3.7 all shipped — M2.6 complete**; **v0.3.8** shipped the full-SDLC verify & operate epic (M3 Wave 1, G8) on the v0.3.x patch line, and **v0.4.0** shipped M3 Wave 2 (principles & standards, G10), and **v0.4.1** shipped the e2e-integrity epic (G13); **v0.4.2** shipped Wave 3's release-versions half — first-class release versions + one-command release cut (**G17**) plus the consumer-general program (**C-20** + the Consumer-repo-generality principle); **v0.4.3** shipped the generated-doc-quality epic (**G36**); **v0.4.4** shipped the brownfield requirements-extraction epic (**G37**) — the new `/acs:create-requirements` skill, and **v0.4.5** shipped the readable/audience-aware-docs + configurable design/spec-templates epic (**G38, G39**); the **v0.4.6+ delivery waves** (M3 Wave 4) — org-level policy/scale (G12, G24) — are the next major milestone track after them (team-shared delivery state, **G23**, is deferred to a post-GA milestone — see M8)), followed by a **tentative pre-GA
sequence v0.6.0 → v0.7.0 → v0.8.0 toward GA v1.0** (shifted by one minor as
v0.5.0 was taken by the skills-independence refactor), defined once the v0.4.x
waves ship.
**The v0.4.x waves, and the pre-GA v0.5.0→v0.6.0→v0.7.0 sequence behind them, are
sequenced by what flagship external-consumer-product delivery needs first** — see
**G30** (`prd.md`) — ahead of any features that do not serve that near-term
delivery-readiness priority. The **tabp plugin track is retired** — see the
retired stub below; it is no longer a committed milestone. Future plugins add
their own track here without restructuring the existing tracks.

## Release versions

Additive index sitting above the milestone narrative below (C-8): no existing
milestone/version label or wave text in this file is removed, moved, or
renamed by adding this table — it maps each release version to the
milestone/wave it is the version-home of, plus the epic(s) it delivers, per
[ADR 0053](../architecture/adr/0053-release-versions-roadmap-mapping-table.md).
**Decoupled from the cut skill:** `/acs:release`/`release_notes.py` never read
this table for ticket→version resolution — they resolve via the merged-ticket
archive/`git log` instead; a gap in this table can never break a release cut.

| Release version | Milestone / Wave | Epic(s) delivered | Status |
|---|---|---|---|
| v0.1.0–v0.1.2 | M1 — Foundation | marketplace/plugin skeleton; deterministic layer; skills+agents; quality systems; test suites | shipped |
| v0.2.0 | M2 — Hardening (exit) | E1 behavioral eval harness; E5 convention enforcement & repo hardening | shipped |
| v0.3.0 | M2 exit — dogfood + metrics + complexity-adaptive | E3 dogfood; E4 acs:metrics dashboard *(removed by ADR 0104)*; complexity-adaptive delivery G14/G15/G16 | shipped |
| v0.3.4 | M2.5 | `/acs:setup` init-prompt configuration-completeness — G21 slice | shipped |
| v0.3.5 | M2.6 — Group A core | PR metadata acs sets on create/update — G22 | shipped |
| v0.3.6 | M2.6 — status + remaining fields | full-lifecycle ticket Status + reviewers/priority/points/parent — G22 | shipped |
| v0.3.7 | M2.6 — dynamic lane | dynamic (mid-flight) lane correctness — G25 | shipped |
| v0.3.8 | M3 Wave 1 | full-SDLC verify & operate — G8 | shipped |
| v0.4.0 | M3 Wave 2 | principles & standards + brownfield standardization — G10 | shipped |
| v0.4.1 | M3 e2e integrity | enforceable e2e integrity — G13 | shipped |
| v0.4.2 | M3 Wave 3 — release versions | first-class release versions + one-command release cut (G17) — {MAR-128}; consumer-general program (C-20 + Consumer-repo-generality principle) — {MAR-132, MAR-133} | shipped |
| v0.4.3 | M3 Wave 4 — generated-doc quality | generated-doc quality (G36) — {MAR-136} | shipped |
| v0.4.4 | M3 Wave 4 — requirements extraction | brownfield requirements extraction / `/acs:create-requirements` (G37) — {MAR-142} | shipped |
| v0.4.5 | M3 Wave 4 — readable docs + doc templates | readable audience-aware docs + configurable design/spec templates (G38, G39) — {MAR-149} | shipped |
| v0.4.6+ | M3 Wave 4 | org-level enforcement/scale (G12, G24) + remaining polish epics | planned |
| v0.5.0 | M3 Wave 4 — skills independence | declarative pipeline order (`workflows/ship.yaml` + `workflows/phases.yaml`, `acs.py workflow show/validate/next`); hooks keep input checks and safety brakes only, so every skill is runnable on its own (ADR-0089); ticket documents move to `docs/tickets/<ID>/` with a derived status (ADR-0090; no longer written since ADR-0128 — a run's documents live one folder per phase); six new Build/Test skills (`analyze-requirements`, `create-impl-plan`, `create-api-contract`, `create-test-docs`, `create-e2e-tests`, `run-e2e-tests`); `/acs:ship` becomes a ticket-id loop that fans independent steps out in parallel; the Design phase's low-level design lands per feature — `/acs:create-data-design` and `/acs:create-flows` ([ADR-0126](../architecture/adr/0126-lld-data-design-and-flows.md)), then `/acs:create-api-contract` moved out of `ship.yaml` into Design, writing the living `lld/<feature>/api/` documents only, with `/acs:code` making any machine-readable contract files from the plan (P5 delivered, [ADR-0134](../architecture/adr/0134-api-contract-is-a-design-document.md)); `create-tech-design` (P6 delivered, [ADR-0135](../architecture/adr/0135-create-tech-design.md)) and `docs-sync` keeping each feature's `lld/` current and moving a matching design to `implemented` (P7 delivered, [ADR-0137](../architecture/adr/0137-docs-sync-keeps-the-feature-lld-current.md)); `breakdown-ticket` replacing `create-ticket --fan-out` and `split`, with `create-ticket` drafting through a type author and a reviewer and `bug` as a ticket type (P8 delivered, [ADR-0138](../architecture/adr/0138-breakdown-ticket-and-typed-ticket-authors.md)) | in progress |
| v0.6.0 | M4 | headless unattended runner (G34); Codex CLI trigger + light authoring (G6) | tentative |
| v0.7.0 | M5 | Notion/remote-docs backend (G6) | tentative |
| v0.8.0 | M6 | non-GitHub forges; scheduled tracker-sync; cross-machine handoff (G6/G2) — ticket handoff between members delivered early ([ADR-0131](../architecture/adr/0131-ticket-handoff-between-members.md)); a shared workspace remains | tentative |
| v1.0 | M7 — GA | no committed epics yet | future |
| post-GA (v1.x) | M8 — post-GA | team-shared delivery state (G23) | future |

## acs plugin track

### M1 — Foundation (v0.1.x) — *implemented*

Epic-level scope (retrofit; built before dogfooding began):

- Marketplace + plugin skeleton (manifests, CI, release automation).
- Deterministic layer: hooks, gates, workspace/state, locks, metrics *(removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md))*, helper CLIs.
- 32 skills + 46 agent files on disk (verified `ls plugins/acs/skills` = 32,
  `ls plugins/acs/agents` = 46; ADR-0095 added `/acs:code`'s four delivery-path
  legs, which own no agents of their own and spawn `code`'s implementer); the
  reflection (write → judge) protocol is active on the fourteen authoring skills,
  each over subagents named for its own work
  (ADR-0109: e.g. `create-prd`'s and `manage-roadmap`'s surveyor, author and reviewer,
  `create-impl-plan`'s planner and plan-reviewer); no skill has a planning
  pass before its writer since ADR 0092; `/acs:code` spawns implementers and
  is judged by `/acs:review-code`; `/acs:create-ticket` drafts through one
  author per ticket type and a reviewer (ADR-0138); the three apply-work skills
  (`/acs:breakdown-ticket`, `/acs:create-pr`, `/acs:merge-pr`) run inline with no
  subagent; the read-only `/acs:audit-design` spawns gap analysts and reports
  design ↔ code gaps (ADR-0122); the read-only `/acs:audit-security` spawns
  auditors per security category and one refute-by-default adjudicator per
  candidate finding, and reports only (ADR-0123). Task/result messaging, phase
  artifacts.
- Quality systems: grounding rules, clarification ledger, completion reports,
  size control, `docs_only`, e2e layer, living-architecture enforcement.
- Test suites: deterministic-layer integration tests + prose contract tests; CI green.

### M2 — Hardening (v0.2)

Sequenced, not flat: M1 proved only the deterministic layer (hooks, schemas,
Python units). The agentic behavior of the 12 skills is still unverified in a
real consumer repo, which orders the work below — validate by hand, then
systematize as evals, then dogfood. Tracker-sync runs as an independent,
lower-priority track. Goal references (G1–G6) point at
[`prd.md`](prd.md#goals--success-metrics).

#### M2-0 — Validation spike *(prerequisite, ~1 session)*

Traces G1, G2, G6. Install published v0.1.1 into a throwaway consumer repo; run
`/acs:setup` → `/acs:create-ticket` → `/acs:ship` on a trivial change. Assert
that workspace partitions, hook gates (exit-2 blocks), and the PR flow match
the docs. Step-by-step runbook with per-step assertions:
[m2-0-validation-spike.md](spikes/m2-0-validation-spike.md).

> v0.1.1 was the first fast-follow: v0.1.0 failed to load on install
> (duplicate hooks reference), so v0.1.1 is the build the spike targets.

- **Done when:** a clean end-to-end run, or a logged defect list cut as a
  fast-follow **v0.1.2**. Gates the dogfood epic (E3).
- **Status (2026-06-13):** ✅ **green** — clean end-to-end run against v0.1.2
  (G1/G2/G6 observed, ~$2.43 measured for G5; one doc-only nit, no product
  defects). See the run record in
  [m2-0-validation-spike.md](spikes/m2-0-validation-spike.md#run-record).

#### Epic E1 — Behavioral eval harness *(M2 backbone)*

Traces G1, G3, G4, G5. The regression net that makes dogfooding and every
future change safe; built on what M2-0 learns by hand.

All four sub-epics were implemented in `evals/behavioural/` (since retired — the suite is now `claude plugin eval` case files at [`plugins/acs/evals/`](../../plugins/acs/evals/README.md)): a tiered
runner (free deterministic checks + paid `claude -p`), a `Sandbox`/`Check`
harness asserting on workspace artifacts, and 8 scenarios covering G1–G4,
G8+G9, G11, plus cleanup. The 6 free/paid scenarios (`s01`–`s06`) validated
green against installed v0.1.2; the 2 forge-tier scenarios
(`fanout_tracker_sync`, `create_pr_forge`) skip cleanly with no target
configured and have not yet been validated against a live remote.

- **E1.1 (done)** — `claude -p` scenario runner + sandbox + artifact assertions;
  seed scenarios `install_gate_smoke` (free, G1) and `create_ticket_artifacts`
  (paid, G1).
- **E1.2 (done)** — `skill_triggers` (paid): one un-named request per skill
  routes to the right skill — target all 32 green across 38 probes (matches
  `s04_skill_triggers.py`'s 32-skill routing coverage, up from the original 12,
  which is every one of the 32 shipped skill directories: the `test` alias, once
  the one unprobed directory, is gone, and `/acs:metrics` and `/acs:usage` left
  with their probes by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md), and `/acs:project`, its two legs and
  `/acs:create-requirements` with theirs by [ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md), while `/acs:audit-design` arrived with its own by [ADR-0122](../architecture/adr/0122-design-versions-and-gap-detection.md) and `/acs:audit-security` with its own by [ADR-0123](../architecture/adr/0123-audit-phase-and-audit-security.md), and `/acs:create-docs` left with its own by [ADR-0124](../architecture/adr/0124-remove-create-docs.md), while `/acs:create-data-design` and `/acs:create-flows` arrived with theirs by [ADR-0126](../architecture/adr/0126-lld-data-design-and-flows.md), and `/acs:set-doc-status` with its own by [ADR-0130](../architecture/adr/0130-prd-versions-and-set-doc-status.md), and `/acs:breakdown-ticket` with its own by [ADR-0138](../architecture/adr/0138-breakdown-ticket-and-typed-ticket-authors.md), and `/acs:manage-roadmap` with its own by [ADR-0145](../architecture/adr/0145-roadmap-is-its-own-skill.md), and `/acs:brainstorm` with its own by [ADR-0152](../architecture/adr/0152-brainstorm-before-the-prd.md)). The four internal
  legs — `/acs:code`'s delivery-path legs (ADR-0095) — are probed by explicit invocation plus a negative saying a
  description of the leg's subject must reach its entry point; the four doc-set
  legs were folded into `/acs:create-docs` by ADR 0094, which ADR 0124 then
  removed with its probes). The 20
  description probes measured before the refactor are green; everything added
  since — the 3 MAR-575 probes, the 6 new Build/Test and umbrella probes, and
  the 6 legs' explicit + negative pairs — is authored and first measured by the
  next paid run. Superseded as the routing instrument by acs-evals, whose
  `routing.json` measurement covers every shipped skill with 43 probes × 5 runs
  against a promoted baseline — strictly stronger than `s04`'s single sample,
  which is kept on demand only.
- **E1.3 (done)** — `resume_and_verify` (paid) covers G2 (resume-from-state),
  G3 (verifier-clean within the cap), and G4 (PR ≤ ~400 lines, as the seed
  diff); `session_end_safety_net` (free) covers the SessionEnd cleanup. `s03`
  (`resume_and_verify`) and `s02` (`create_ticket_artifacts`) are superseded by
  acs-evals' PIPE-* scenarios, which drive `/acs:code` and `/acs:docs-sync`
  end-to-end against a real fixture app; the free SessionEnd smoke stays here.
- **E1.4 (done)** — the **free** tier is wired into
  [`.pre-commit-config.yaml`](../../.pre-commit-config.yaml) as the
  `acs-free-evals` hook (gate + SessionEnd smoke, `$0`, no `claude`), running on
  every commit that touches the plugin or harness — locally and in the
  *Pre-commit hooks* CI job (`ACS_EVAL_SOURCE=1`, so it tests the committed
  source). The **paid** tier is a local, on-demand developer action; there is no
  dedicated eval CI workflow. (A 2026-06-14 CI dispatch had confirmed the full
  paid path runs green in CI before paid was moved local-only.) Since **MAR-579**
  it is no longer this repo's per-ticket gate either: `.acs/settings.json` carries
  no `tests.e2e`, so `/acs:ship`'s post-code test step resolves off. PRs
  here are gated by the plugin's unit suite, the coverage hard-fail and the free
  pre-commit eval tier; acs-evals' tier-1 golden suite (deterministic) becomes
  this repo's per-PR CI brake once a workflow is wired to run it. The suite
  itself was then **imported into this repository** at `evals/` (since
  retired for [`plugins/acs/evals/`](../../plugins/acs/evals/README.md)), so the brake no longer
  waits on a sibling checkout at a pinned ref — only the
  workflow is decided, not yet landed, and `.github/workflows/` still carries
  no eval job. Paid measurement runs at release cadence from that same suite.

#### Epic E2 — Tracker-sync depth *(parallel, lower priority)*

Traces the "team on a shared repo" persona. Independent of E1/E3 — slot in once
dogfooding is rolling.

- Conflict-resolution UX, bulk import, epic-link fidelity on GitHub
  Projects.

#### Epic E6 — Tracker-first delivery (PRD-optional mode) *(Must-have — urgent; builds on E2)*

Traces **G11** (+ the Team-with-a-tracker-only-PO persona) and the acs Must-have
**Tracker-first delivery (PRD-optional mode)** feature
([`prd.md`](prd.md#features-moscow)). Builds on E2's import/sync depth: a team with
**no PRD/roadmap/architecture** delivers a remote-tracker-defined ticket through the
**same gated pipeline**.

- **E6.1 — Configurable governance mode.** A setting that turns on tracker-first /
  PRD-optional delivery; when upstream docs are absent the imported tracker issue
  (description + acceptance criteria) is the requirement source of truth. *(Config key
  name + explicit-opt-in vs auto-detect resolved in this epic's design phase.)*
- **E6.2 — Graceful conformance-chain degradation.** A missing upstream artifact
  (PRD/architecture) makes only its own trace step N/A — never a hard block — while
  gates (TDD, coverage, review, audit, merge readiness) stay unchanged.
- **E6.3 — Divergence behavior (C-3).** No PRD ⇒ tracing N/A, tracker governs,
  nothing flagged; PRD present ⇒ keep today's behavior (trace, flag divergence, user
  decides).
- **E6.4 — Validation.** Prove a PRD-less repo delivers a tracker-defined ticket
  end-to-end with 0 gate escapes and 0 missing-upstream hard-blocks (G11 metric).

Opt-in reverse-bootstrap (seeding a baseline `prd.md`/architecture from imported
tickets + codebase) is a Could-have growth path; it is not part of this milestone and
has no separate milestone — tracker-first delivery works without it.

**Deferral:** the MECHANISM (config key, opt-in vs auto-detect, design-step
optionality) is determined in this epic's design phase; this milestone states what
to deliver. E6 builds on E2.

#### Epic E5 — Convention enforcement & onboarding/repo hardening *(shipped in v0.2.0)*

Traces G9 (+ the Tech-lead persona). The v0.2.0 release that this roadmap entry
records — what actually shipped under the M2 hardening banner. Delivers the PRD
Must-have convention-enforcement, `/acs:install-hooks`, and Step 0b preflight
features.

- **E5.1 — Step 3 repo-side CI convention check.** `/acs:setup` Step 3 (`setup_wizard.py apply`) scaffolds
  `.github/workflows/acs-conventions.yml` backed by a stdlib-only
  `.acs/ci/check-conventions.py` (fail-closed; modes `pr` / `pre-push` /
  `commit-msg`), config-driven local git hooks (`commit-msg` + `pre-push`), and a
  new `enforcement` settings block
  (`checks.{branch_name,pr_title,pr_description,acs_label,commit_message}`,
  `require_label`, `exempt_label` default `acs-exempt`, `exempt_branches`,
  `pr_description_sections`). Observed live on this repo: ruleset 17602044 is
  `active` on `main` with "Branch / PR / commit conventions" among the required status-check
  contexts (`gh api repos/:owner/:repo/rulesets/17602044`). **Narrowed (MAR-592,
  ADR 0106): the CI check now enforces one rule, that the PR description names
  its ticket; `checks.pr_title`, `checks.pr_description`, `checks.acs_label` and
  `pr_description_sections` are retired (accepted and ignored), and the local
  hooks keep the branch-name and commit-subject checks.** The job keeps its name.
- **E5.2 — `/acs:install-hooks` skill** + committed `.acs/ci/install-hooks.sh`.
  The per-clone `pre-commit install` equivalent for acs; the committed script
  lets teammates install the local hooks without the plugin.
- **E5.3 — `/acs:setup` Step 0b toolchain preflight.** Detects and offers to
  install `git`, `python3`, `gh`, `pre-commit`, `xmllint`, `acli` with
  per-platform install commands, so onboarding fails up front with consent.
- **E5.4 — Repo hardening.** This repo is public under the MIT `LICENSE`; a branch
  ruleset on `main` requires a PR with squash-only merges, linear history,
  non-fast-forward protection, and the required status checks (Branch / PR / commit
  conventions, secret scan, pre-commit hooks, tests); secret scanning + push
  protection are enabled; Dependabot runs alerts, security updates, and version
  updates. The default `GITHUB_TOKEN` workflow permission is **read**, and
  Actions are restricted to a selected allowlist (`allowed_actions=selected`,
  `github_owned_allowed=true`, `verified_allowed=true`,
  `patterns_allowed=["pre-commit/action@*"]`) — confirmed live via
  `gh api repos/:owner/:repo/actions/permissions` and
  `.../actions/permissions/workflow`; re-confirmable the same way.
- **E5.5 — Escape-hatch merge path + pipeline-as-default guidance (MAR-9, PR #50 — pending merge).**
  Completes the consumer side of the G9 escape hatch and makes the pipeline the default
  rather than only the gate. `/acs:merge-pr --pr <n>` (also `#n` / a PR URL) lands a
  legitimate non-ticket `acs-exempt` PR — same four readiness dimensions and
  branch/worktree cleanup as the ticket path, but resolving no ticket, writing no
  partition/state, and skipping tracker sync and archiving (it once bumped a repo
  `pr_merged` metric, removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md)); it refuses and redirects when the PR is actually ticket-backed.
  `/acs:setup` Step 3 (opt-in, default-on) writes an idempotent, marker-delimited
  `CLAUDE.md` acs-managed block (from `templates/CLAUDE.acs.md`) steering in-repo
  Claude sessions to `/acs:ship` rather than a raw `gh pr create`. Pending merge in
  PR #50; targeted for a v0.2.x release. **The managed block is removed (MAR-592):
  setup no longer writes into `CLAUDE.md`**, and the template is gone; the
  `--pr` merge path is unaffected.

#### Epic E3 — Dogfood acs on acs

Traces all goals (proof by usage). Starts once M2-0 is green and E1 provides a
safety net.

- **E3.1** — First dogfood act: allocate real ticket ids for this M2 plan via
  `/acs:create-ticket` (the plan defines the epics; acs assigns the ids).
- **E3.2** — Every change to this repo ships via `/acs:ship`; PRD/architecture
  amendments via skill re-runs.
- **E3.3** *(the skill it delivered was removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md))* — `acs:metrics` skill delivery: implement the dashboard skill reading workspace artifacts; render the six panels (throughput, funnel, cost/time per step, coverage vs target, review iterations, token burn by role); ship as a new skill in the `acs` plugin. Traces G5, G7. *(The cost half of cost/time per step was removed by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md).)*
- **E3.4** *(removed by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md) — acs no longer ships a status line)* — Status-line refinement (dogfood-driven): both the prompt line and the reflection agent-panel compose with Claude Code's default status line and add acs state on top (default context + acs pipeline/subagent state) instead of replacing it; ships as a maturing refinement to the v0.1 Should-have status-line feature. Traces G7.

#### Epic E4 — `acs:metrics` dashboard *(gates on E1)*

Traces G5, G7. Starts once E1 (eval harness) is green — behavioral evals for
the `acs:metrics` skill land in E1 before the skill ships. **Note (delivered):**
`acs:metrics` (delivery KPIs — throughput, funnel, coverage, review iterations)
shipped alongside a separate `acs:usage` skill (AI spend/tokens/time — its dollar
figures since removed by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md)), splitting
delivery-metrics from AI-spend tracking; both verified on disk
(`plugins/acs/skills/metrics/SKILL.md`, `plugins/acs/skills/usage/SKILL.md`).
**Removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md):** both skills were deleted, together with the usage
recording that fed them (`metrics.json`, per-invocation token counts, the
transcript read); acs records no usage, and tokens, spend and time are Claude
Code's to report.

- **E4.1** — Skill skeleton + data-source wiring (`metrics.json`, `tickets-index.json`, `pipeline-state.json`, `code-state.json`, `create-pr-state.json`).
- **E4.2** — Six dashboard panels implemented and rendered via `show_widget` inline in the Claude Code session.
- **E4.3** — Edge cases: empty workspace, tickets with missing state files, performance target (≤ 5 s for ≤ 50 tickets).
- **E4.4** — Documentation: skill description, usage example in plugin README and `docs/`.

#### Sequence & exit

```
M2-0 spike ─▶ (v0.1.2 if needed) ─▶ E1 harness ─▶ E5 enforcement + hardening ─▶ v0.2.0
                                       │                                          └▶ E2 tracker-sync (parallel)
                                       └▶ E3 dogfood ─▶ E4 acs:metrics ─▶ v0.3.0
```

**M2 exits → v0.2.0 when:** the eval harness is green (E1), the convention-
enforcement + `/acs:install-hooks` + Step 0b preflight features ship (E5), and
the repo is hardened (public/MIT, branch ruleset with required checks, secret
scanning + push protection, Dependabot, read-only `GITHUB_TOKEN` + Actions
allowlist). *(Shipped.)*

**Exits → v0.3.0 when:** ≥ 1 real acs change has shipped via `/acs:ship` (E3
dogfood), PRD metrics G1–G5 and G7 are measured on real runs, and the
`acs:metrics` dashboard skill ships and passes evals (E4).

**Complexity-adaptive delivery shipped to main in v0.3.0** (MAR-56/57/58/59/60/61 merged): the size × stakes four-lane model (TRIVIAL/SMALL/STANDARD/COMPLEX via `derive_lane()`), verifier-as-gate + lane-driven verify depth, mid-flight lane escalation, apply-tier inlining (create-pr/merge-pr/create-ticket inline), in-process XML validation + clarify batching, and create-ticket classification + lane assembly. Traces **G14** (complexity-scaled delivery), **G15** (autonomous fast-lane), **G16** (human-gate on high-stakes). **Superseded in the v0.5.0 line by ADR-0095:** the goals stand, but the routing moved off the ticket and onto the pipeline — one judgement, made by `/acs:ship` from `plan.md`, recorded as a `delivery_path`. The axes, `derive_lane`, `verify_depth` and the mid-flight escalation are retired; apply-tier inlining and the XML/clarify work are untouched.

### M2.5 — v0.3.4 *(shipped)*

A small, near-term interim release that closed the `/acs:setup` configuration-completeness gap ahead of the larger v0.4.x milestone track. **Shipped** via MAR-89 / PR #176 (squash `ad2cafc`); tag v0.3.4 published 2026-07-03.

- **Delivered (MAR-89, PR #176): `/acs:setup` init-prompt configuration-completeness slice (part of G21).** A fresh `/acs:setup` now actively OFFERS every user-configurable `settings.schema.json` key (no user-settable capability reachable only by hand-editing `.acs/settings.json`), closing the three concrete init-prompt gaps:
  1. **Per-role model at specific-version granularity** — the model prompt offers version-pinned choices (e.g. `claude-opus-4-8`, `claude-sonnet-5`) for all four roles, not only coarse tiers (`opus`/`sonnet`). (Strengthens the existing prompt at `setup/SKILL.md`; not a new prompt.)
  2. **Per-role reasoning effort** — a first-class per-role effort choice on a fresh init (previously effort was only an object-shape note, never surfaced as a choice).
  3. **Explicit e2e offer** — e2e is explicitly offered on a fresh init (candidate-detected), not left in the silently-defaultable optional batch.
- **Superseded (MAR-592):** `/acs:setup` now configures only the conventions and the CI that enforces them. The model, effort and e2e offers, and the optional-settings batch, are gone; those settings keep a working default and are edited by hand in `.acs/settings.json`.
- **Delivered the init-prompt slice of G21** and its metric (100% user-configurable keys reachable + the three named offers, verified by a fresh-init walkthrough on the dogfood repo within 1 release).
- **Reconcile note (no duplication):** M3's model+effort polish epic (Wave 4 / v0.4.6+), onboarding polish epic (Wave 4 / v0.4.6+), and e2e integrity E2E-1 (v0.4.1, below in M3) build ON TOP of this init-prompt fix — those waves own only the up-front fail-closed model-id/effort validation, the docs, the broader guided flows, and the e2e CI merge gate; the init-PROMPT piece itself shipped in v0.3.4.
- **Mechanism deferral:** the exact init UX (prompt shape, option ordering, version-pin catalog source) is settled in the implementing ticket's design/spec phase — mirrors the other epics' deferral convention.
- **Traces G21** (extends G7; Solo-developer + Tech-lead personas).

### M2.6 — v0.3.5–v0.3.7 fast-follows — complete tracker & PR metadata sync; dynamic lane correctness

Four small, independently shippable fast-follows sequenced after the shipped v0.3.4 init release and ahead of M3's delivery waves (Wave 1 shipped v0.3.8, Wave 2 shipped v0.4.0, e2e integrity shipped v0.4.1, Wave 3 release-versions half shipped v0.4.2; Wave 4 at v0.4.6+, with team-shared delivery state (G23) deferred to a post-GA milestone). The first three deliver PRD **G22** and the acs Should-have "Two-way tracker sync" feature (Group A + Group B); the fourth delivers **dynamic (mid-flight) lane correctness (G25)**. **Traces G22, G25** (+ the Team-on-a-shared-repo, Tech-lead, and Solo-developer personas). MECHANISM (reviewer source, Project Status option mapping per stage, the priority/story-points/parent field-to-column mapping; the in-flight signal set, detection point, and stage re-entry for G25) is deferred to each slice's design/spec phase, mirroring the other epics' deferral convention.

- **v0.3.5 — PR metadata acs sets on create/update (Group A core).** `/acs:create-pr` sets the PR **assignee** (always the PR author — the authenticated `gh` user running the pipeline, so 0 PRs are left unassigned), **labels beyond `ACS`** (e.g. the type label, mirroring the issue), and adds the **PR itself to the GitHub Project** with field values — on top of the existing `Closes #`/milestone. Delivers G22's PR-assignee metric.
- **v0.3.6 — full-lifecycle ticket Status (Group B status).** Extends the shipped create-ticket (in-progress at create) and merge-pr (Status→Done) transitions with the missing **in-review** transition when `/acs:create-pr` opens the PR, so the GitHub Project Status matches the ticket's true pipeline stage at every stage. Delivers G22's status metric (0 tickets left stale at "in-progress" after PR/merge).
- **v0.3.6 (same cut) — remaining sync fields (Group A reviewers + Group B fields).** Adds PR **reviewers** (source deferred to design) and syncs the remaining ticket fields — **priority**, **story points**, and **parent/epic link** as an explicit named Project field — completing G22's field coverage.
- **v0.3.7 — Epic: dynamic (mid-flight) lane correctness (G25)** *(shipped;
  its mechanism retired by ADR-0095 in the v0.5.0 line — the goal is now met
  by judging the path from the plan instead of correcting a create-time guess
  in flight)*. Hardens the
  v0.3.0-shipped mid-flight escalation (`prd.md` Complexity-adaptive delivery
  feature) from an implicit rider into a validated capability: define the in-flight
  higher-stakes/larger-scope signal set, wire escalation to re-select `verify_depth`
  upward before the verifier runs (re-introducing any skipped decomposition stage),
  support a **user-confirmed** mid-flight de-escalation path (never automatic), and
  validate the G25 metric on the dogfood repo (100% of fast-lane tickets that touch a
  high-stakes surface escalate to ≥ STANDARD before results are presented; 0 silent
  reversals). Builds on the already-shipped `derive_lane()` / mid-flight escalation
  (see M2 sequence & exit above). Maps to PRD **G25** and the acs Must-have
  Complexity-adaptive delivery feature. **Traces G25** (extends G14/G15/G16). The
  MECHANISM (signal set, detection point, stage re-entry, de-escalation confirmation
  UX) is settled in this epic's design phase / an ADR, mirroring this milestone's
  other epic deferrals. **Shipped in v0.3.7** — mechanism settled in ADR 0042;
  G25 validated live on this repo (≥1 real escalation event observed; 100% of
  fast-lane tickets touching a high-stakes surface escalated to ≥ STANDARD
  before results were presented; 0 silent reversals).

### M3 — v0.3.8 → v0.4.6+ (delivery waves)

M3 is no longer one release — it is a **committed sequence of four delivery
waves**, each with its own version home, so a Wave-3+ epic is never implied to
ship in v0.4.0. **Wave 1 SHIPPED as v0.3.8** (full-SDLC verify & operate, G8) —
its design was already settled by [ADR
0011](../architecture/adr/0011-sdlc-doc-sets-quality-and-operations.md), so it needed no
design phase and shipped on the v0.3.x patch line rather than a minor. **Wave 2
SHIPPED as v0.4.0** (principles & standards, G10), and **v0.4.1 SHIPPED the
enforceable-e2e-integrity epic (G13)** (E2E-1/E2E-2/E2E-3), and **v0.4.2 SHIPPED Wave 3's release-versions half** (first-class release versions + one-command release cut, G17, plus the consumer-general program — C-20 + the Consumer-repo-generality principle). **v0.4.3 SHIPPED the generated-doc-quality epic (G36).** **v0.4.4 SHIPPED the brownfield requirements-extraction epic (G37)** — the new `/acs:create-requirements` skill. **v0.4.5 SHIPPED the readable audience-aware docs + configurable design/spec templates epic (G38, G39).** Team-shared delivery state (G23) is deferred to a post-GA milestone (**M8 — post-GA**), after GA v1.0 — it is no longer part of the road to v1.0.
The Wave-3 release-versions slot (shipped v0.4.2), the shipped generated-doc-quality slot (v0.4.3), the shipped brownfield-requirements-extraction slot (v0.4.4), the shipped readable-docs + doc-templates slot (v0.4.5), and Wave 4 (v0.4.6+) queue on the v0.4.x line:

| Wave | Version home | Theme |
|------|---------------|-------|
| **Wave 1 (shipped)** | **v0.3.8** | Full-SDLC verify & operate (G8) |
| **Wave 2 (shipped)** | **v0.4.0** | Principles & standards (G10) |
| **e2e integrity (shipped)** | **v0.4.1** | Enforceable e2e integrity (G13) |
| **Wave 3 — release versions (shipped)** | **v0.4.2** | First-class release versions + one-command release cut (G17) + consumer-general program (C-20 + principle) |
| **Generated-doc quality (shipped)** | **v0.4.3** | Generated-doc validity gate (G36) |
| **Requirements extraction (shipped)** | **v0.4.4** | Brownfield requirements extraction (G37) |
| **Readable docs + doc templates (shipped)** | **v0.4.5** | Readable audience-aware docs + configurable design/spec templates (G38, G39) |
| **Wave 4** | **v0.4.6+** | Org-level policy/scale (G12, G24) + remaining polish epics |

**Wave 4's version home is open-ended (`v0.4.6+`)**: its remaining epics have no
committed order, so as slices get committed they may split across v0.4.6,
v0.4.7, v0.4.8… without renumbering anything above. (v0.4.5 shipped the first Wave-4 slice — readable audience-aware docs + configurable design/spec templates, G38/G39.)

*(Init-prompt configuration-completeness for G21 ships in v0.3.4 — see M2.5;
M3 retains up-front model-id/effort validation, docs, broader guided flows,
and the e2e CI merge gate — see Wave 4 below.)*

**G33 full-SDLC phase-coverage note:** Waves 1-4, **together**, deliver PRD
**G33**'s phase-coverage commitment — Wave 1 (v0.3.8) closes quality/operate
(`/acs:create-quality`, `/acs:create-operations`, `/acs:test`, **G8**), Wave 2
(v0.4.0) closes standards/principles (**G10**), **v0.4.2** closed release
(**G17**, shipped), and Wave 4 (v0.4.6+) closes the remaining observability item
(**G19**). No version reshuffle: this is a mapping note over the four waves
already committed above, plus the deliberate **no-deploy-skill position** they
collectively encode (`/acs:setup` installs the CI gates,
`/acs:create-operations` documents runbooks, the release tag triggers the
consumer repo's own CD — no acs deploy skill). **G35 (operating-model role
accountability)** is a documentation artifact **satisfied at this amendment's
landing release** — no separate epic; re-checked each release the skill set
changes.

**Amendment — design-phase entry-point fold (ADR 0091) and the doc-set fold
(ADR 0094).** The phase coverage above is unchanged, but the **commands** that
reach three of those phases are not what the wave notes say. `create-project`
and `standardize-project` are internal legs of `/acs:project`, which picks its
mode from declared on-disk evidence rather than making the user choose
greenfield vs brownfield; each leg kept its own gate, executor + verifier pair, delivery ticket
and PR. `create-quality`, `create-operations`, `create-principles` and
`create-standards` went further: ADR 0094 folded them into
`/acs:create-docs <set|all>` outright — one hooked skill, one executor +
verifier pair, one delivery ticket per set — so no wave's delivered scope moved
and no phase lost its operating skill. Read the `/acs:create-quality`-style
spellings in the wave notes below as the doc set `/acs:create-docs` delivers,
not as commands. `/acs:test` likewise reads as `/acs:run-e2e-tests` since the
skills-independence refactor left `test` behind as a one-release alias.
[ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md) (2026-10-04) later removed `/acs:project`, both of its legs and
`/acs:create-requirements`: a greenfield scaffold is ordinary ticket work
(`/acs:create-ticket "Scaffold the repository per the architecture docs"`,
then `/acs:ship`), the CI gates and the e2e workflow/runner templates come from
`/acs:setup`, and the principles and standards from `/acs:create-docs`.
[ADR 0124](../architecture/adr/0124-remove-create-docs.md) (2026-10-04) then
removed `/acs:create-docs` itself: the quality, operations, principles and
standards docs are hand-written by the role that owns each, and the skills
that read them find them where the repo keeps them. The wave notes below that
name those skills record what shipped then.

#### Wave 1 — v0.3.8 (shipped)

Starts now, in parallel with M2.6 — ADR 0011 already settles its design.
Delivers PRD **G8**. Child order:
`/acs:create-quality` → `/acs:create-operations` → `/acs:test` (in that
order — `/acs:test` is last because it needs the `suites` generalization of
`settings.e2e` that this same epic introduces).

- **Epic: full-SDLC verify & operate** — acs maintains the `quality/` and
  `operations/` doc sets for consumers via `/acs:create-quality` and
  `/acs:create-operations` (test strategy + release/ops runbooks, from
  templates), and adds **`/acs:test`** — a standing, schedulable skill that runs
  the product's suites, triages regressions, and opens a ticket per failure
  (closed loop). `settings.schema.json` gains a path key per set (removed
  again by [ADR-0102](../architecture/adr/0102-documents-are-found-not-configured.md)) and a `suites` map; `/acs:setup` defaults them. Skill count 16 → 19. Traces
  **G8**. Design: [ADR 0011](../architecture/adr/0011-sdlc-doc-sets-quality-and-operations.md).
  All design skills also gain a shared **design-time consistency step** — detect
  doc gaps/staleness across the graph and recommend adjustments in-session, no
  separate tooling ([ADR 0012](../architecture/adr/0012-design-time-doc-consistency.md)).

**Cross-wave dependency:** whichever of Wave 1's `/acs:test` (this epic) and
the e2e-integrity epic (v0.4.1) lands second rebases on the first's
`settings.e2e`/`suites` schema shape, since both touch the same config surface.

#### Wave 2 — v0.4.0 (shipped)

Delivered PRD **G10** (principles & standards + brownfield standardization). The
enforceable-e2e-integrity epic (**G13**) that this wave originally bundled now
ships as its own **v0.4.1** release — see the e2e-integrity section below.

- **Epic: principles & standards doc layer + brownfield standardization** — acs
  maintains two more living doc sets for consumers: **principles/** (engineering
  principles, e.g. `/acs:create-principles`) and **standards/** (coding
  standards/conventions, e.g. `/acs:create-standards`), each a product-level
  producer with templates and an executor/verifier pair (its planner retired by ADR 0092), following ADR
  0011's one-skill-per-set pattern. The sets extend the conformance chain to
  **PRD → architecture → standards → design → specs → code** — design and code
  verifiers check conformance (no silent waivers). `/acs:create-architecture`'s
  output set gains a **project-structure target** document (intended repo layout
  from the C4 views). A new brownfield skill **`/acs:standardize-project`**
  (separate from greenfield-only `/acs:create-project`) audits an existing repo
  against its standards docs, that project-structure target, and acs-readiness
  tooling, then **additively** sets up the missing docs/config/tooling as one
  reviewed PR — **never moving or renaming existing source**; structural gaps
  become recommended follow-up tickets (additive-only guardrail, C-2). Maps to
  PRD G10 and the acs Could-have features. `settings.schema.json` gains a
  path key per set (removed again by ADR-0102); `/acs:setup` defaults them. Skill count grows
  accordingly. Traces **G10** (+ the Tech-lead persona).

#### e2e integrity — v0.4.1 (shipped)

Delivers PRD **G13** (enforceable e2e integrity). **E2E-2 hard-depends on
`/acs:standardize-project`** (shipped in Wave 2 / v0.4.0); **E2E-1** (the
required e2e merge gate) may start independently.

- **Epic: enforceable e2e integrity (opt-in merge gate + brownfield e2e scaffolding)** — extends the already-shipped opt-in e2e layer (M1) with enforcement and brownfield onboarding. Three deliverables:
  - **E2E-1 — Optional required e2e merge gate.** `/acs:setup` scaffolds a repo-side e2e CI workflow + runner from `settings.e2e` and, opt-in, wires it as a REQUIRED status check on the protected default branch — a red e2e becomes a fail-closed merge brake (symmetric to E5's convention gate and the coverage hard-fail), making `/acs:merge-pr`'s report-only CI read enforceable via branch protection. The fresh-init EXPLICIT e2e OFFER (raising e2e from silently-defaultable to explicitly-offered at init, G21) ships in **v0.3.4** (M2.5); E2E-1 here adds only the CI workflow + required-status-check gate on top of an already-offered e2e config. Maps to PRD acs Should-have (e2e bullet). Traces **G13**, **G9**.
  - **E2E-2 — Brownfield e2e scaffolding via `/acs:standardize-project`.** The greenfield-only `/acs:create-project` e2e scaffolding gains a brownfield counterpart: `/acs:standardize-project` additively scaffolds the e2e CI workflow + runner for an EXISTING repo that lacks one, as part of its one reviewed PR — never moving or renaming source (C-2). Maps to PRD acs Could-have (`/acs:standardize-project`). Traces **G13**, **G10**.
  - **E2E-3 — Measured e2e integrity (G13).** Validate the metric on the dogfood repo: 0 PRs merged with a red e2e suite (gate enabled) and 100% of user-facing-surface specs declare e2e impact, per release. Maps to PRD **G13**. **Validated 2026-07-12 (MAR-127)** — see the `prd.md` G13 annotation for the recorded result (sub-metric (a) vacuous-0, gate not yet wired; sub-metric (b) 2/2 = 100%).
  The opt-in invariant holds throughout: `tests.e2e` unset = no e2e suite, no gate.

**Cross-wave dependency:** see Wave 1 above for the `/acs:test`/e2e schema-rebase note.

#### Wave 3 — release versions — v0.4.2 (shipped)

Delivered PRD **G17** (first-class release versions + one-command release cut)
plus the consumer-general program (**C-20** + the Consumer-repo-generality
principle). G17 pairs with Wave 1's operations/release runbooks
(`/acs:create-operations`).

- **Epic: first-class release versions + one-command release cut** — acs models release **versions as first-class planning units** distinct from milestones, with an explicit version → milestone/epic mapping, AND gains a capability to **cut a release**: aggregate the merged tickets belonging to a version into changelog/release notes, bump the version, tag the commit, and create the GitHub release — filling today's manual "release: cut vX.Y.Z" gap. Likely a new producer/apply-work skill (e.g. `/acs:release`) — name/shape is MECHANISM. Reuses `gh` and the existing `marketplace.json`/`plugin.json` version-bump + Release-workflow precedent (README "Releasing & updating"). The cut is **settings-driven / consumer-general** — a `.acs/settings.json` `release` block generalizes the `marketplace.json`/`plugin.json` bump precedent, with this marketplace as **profile #1** and a consumer product repo pointing at its own artifacts + CD (see PRD **C-20**). Maps to PRD **G17** and the acs Should-have "First-class release versions + one-command release cut" feature. **Traces G17 (+ the Tech-lead persona).** The MECHANISM (skill name/shape, version-object schema, changelog-aggregation source, tag/GitHub-release implementation) is settled in this epic's design phase / an ADR, consistent with how this milestone's other epics defer mechanism. **(Shipped in v0.4.2 — G17 epic MAR-128: MAR-129 settings-driven `/acs:release`, MAR-130 Release-versions table; consumer-general program C-20/MAR-132 + Consumer-repo-generality principle/MAR-133.)**

#### Wave 4 — v0.4.6+

Delivers PRD **G12** (org-level enforcement policy) and **G24** (org-scale
settings & workspace distribution — extends G12: G12 is the non-overridable
mandate/floor half, G24 is the overridable defaults/distribution half), plus
the remaining polish epics below **in no committed order**. Because the order
inside Wave 4 is uncommitted, its version home is left open-ended
(`v0.4.6+`) — see the note at the top of M3.

- **Epic: org-level enforcement policy (org & department layers)** — acs gains an ordered
  **policy-source chain** above today's user + team(project) layers. An organization (and
  optionally a department/sub-group) defines **shared defaults** (overridable convenience
  config, resolved most-specific-wins by extending the existing cascade) and **enforcement
  mandates** (non-overridable floors — required convention/security/standards checks; repo
  may tighten not loosen; no repo self-exemption; org-granted, audited exemptions; rule
  provenance). The enforceable part comes from an org-controlled source the repo cannot
  edit (e.g. GitHub org rulesets / org-required workflows / a versioned policy pack) and/or
  inverted floor precedence — never a developer-home file. Floors **compose down the
  hierarchy**: a department may tighten the org floor (never loosen it), a project may
  tighten both, and exemptions are granted only at the layer that owns the mandate.
  Additive and non-breaking (no org source ⇒ today's behavior). Connects to the standards
  layer (org policy can mandate G10 conformance as a floor once it ships). Maps to PRD
  **G12** and the new acs Could-have feature. The MECHANISM is settled in this epic's
  **design phase / an ADR**, consistent with how the Notion/remote-docs and standards
  epics defer mechanism. Traces **G12** (+ the Org/Platform-admin persona).
- **Epic: org-scale settings & workspace distribution (G24)** — adds the *defaults*
  half to the org-policy layer: an org-controlled source distributes shared
  non-enforcement defaults (models, tracker, doc paths, formats) + a workspace
  convention across the full **org → department → project** cascade, resolved
  most-specific-wins (a repo may override a default), additive and non-breaking (no
  org source ⇒ today's behavior). Sequenced alongside the org-level enforcement policy
  epic above — G12 stays the non-overridable mandate/floor half, G24 is the overridable
  defaults/distribution half. Maps to PRD **G24** and the acs Could-have "Org-scale
  settings & workspace distribution" feature. **Traces G24 (extends G12; + the
  Org/Platform-admin and Team-on-a-shared-repo personas).** The MECHANISM (org/department
  source format, distribution transport) is settled in this epic's design phase / an ADR.
- **Epic: org/department-shared context lifecycle (G28)** — organizations and
  departments maintain shared, versioned/pinned context doc sets (standards,
  principles, similar sources); projects consume at a pinned version; acs verifiers
  surface drift (pinned vs current version) and provenance (which level a rule came
  from). Builds on the org/department cascade above and the principles/standards
  doc-set epic. Maps to PRD **G28** and the acs Could-have "Org/department-shared
  context lifecycle" feature. **Traces G28 (+ the Org/Platform-admin persona).** The
  MECHANISM (versioning/pinning format, drift-detection transport) is settled in this
  epic's design phase.
- **Epic: department metrics rollups** *(retired by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md) — acs records no
  usage and ships no dashboard to roll up)* — extends the `acs:metrics`/`acs:usage`
  dashboard surface with project → department → org rollups of delivery
  throughput/cost metrics (token and time figures — acs records no dollar figure
  since [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md)), read-only from existing workspace artifacts (same
  no-new-config discipline as G7). Maps to PRD **G24**/**G19** and the acs Could-have
  "Department metrics rollups" feature. **Traces the Org/Platform-admin persona +
  G24 (relates to G19).** The MECHANISM (rollup source, org/dept grouping key) is
  settled in the implementing ticket's design/spec phase.
- **Epic: human-readable doc management (readability verifier-gate, G29)** — every
  acs producer skill's verifier gains readability checks — progressive disclosure,
  evidence archived to appendices, TOC on long docs, no mega table cells — enforced as
  blocking findings, mirroring the G10 standards-conformance verifier-gate. Pairs with
  constraint C-15 (evidence archived, not inlined). This epic commits the
  **capability** (the per-producer verifier readability gate); it does NOT include the
  one-off content-preserving restructure of the existing `prd.md`/`roadmap.md`, which
  is a separate scope-guarded follow-up run. Maps to PRD **G29** and the acs Could-have
  "Human-readable doc management" feature. **Traces G29 (+ all producer-skill
  personas).** The MECHANISM (per-producer readability checks, appendix/history
  layout) is settled in the implementing epic's design phase.
- **Epic: generated-doc validity gate (diagram-lint + structure-conformance, G36)** —
  promotes today's soft "diagrams present … and syntactically plausible" verifier check
  (`create-design/SKILL.md`) plus the marketplace-only `mermaid-lint` pre-commit/CI hook
  (`.pre-commit-config.yaml`, `tests/acs/mermaid_lint.py`) into a **verifier-enforced,
  consumer-general** delivery-contract gate: every doc-producing skill's verifier
  (`create-prd`, `create-architecture`, `create-design`, `create-project`,
  `create-principles`, `create-standards`, `create-quality`, `create-operations`) blocks
  (i) any invalid Mermaid diagram in a skill that emits diagrams (today
  `create-architecture`, `create-design`) and (ii) any doc missing its skill's required
  sections. Pairs with the readability-gate epic above (**G29**) — same per-producer
  verifier surface — without restating it: G29 owns line-length/cell micro-readability,
  G36 owns diagram-validity + structure-conformance. Maps to PRD **G36** and the acs
  Could-have "Generated-doc validity gate" feature. **Traces G36** (extends G29; + all
  producer-skill personas). The MECHANISM (which lint; whether `mermaid_lint.py` is
  promoted into the plugin as the shared stdlib helper the verifiers import; the exact
  structure-conformance check shape) is settled in this epic's design phase, per **C-21**. **(Shipped in v0.4.3 — G36 epic MAR-136: MAR-137 #262, MAR-138 #263.)**
- **Epic: readable audience-aware docs + configurable doc templates (G38, G39)** —
  extends the readability-gate epic (**G29**, above) and the generated-doc
  validity-gate epic (**G36**, above) on the same per-producer verifier surface,
  in three threads: (i) **promote** audience-style from advisory → **blocking**
  and **extend it to `create-spec`** (create-project N/A — scaffolding);
  (ii) **relocate** code-evidence citations out of the human-facing
  `docs/architecture` / `docs/requirements` bodies into a machine-facing
  sidecar/appendix — **G37's 100%-code-cited contract preserved, citations
  relocated not deleted (C-23)**; (iii) add **`formats.design_template` /
  `formats.spec_template`** mirroring `formats.pr_description_template` +
  `enforcement.pr_description_sections` (**C-24**). Maps to PRD **G38** and
  **G39** and the two new acs Should-have features. **Traces G38, G39** (extends
  G29 + G36; + the Solo-developer, Tech-lead, and AI Quality & Evals Engineer
  personas). The MECHANISM (which skills go blocking, the sidecar shape, the
  `formats` schema keys, reconciliation with the skills' existing
  `required_sections`) is settled in this epic's design phase, per **C-21**. **(Shipped in v0.4.5 — G38/G39 epic MAR-149: MAR-150 #284, MAR-151 #285, MAR-152 #286.)** Of thread (i)/(iii) above,
  the `create-spec` extension target and `formats.spec_template` were
  retired outright in v0.4.6 when MAR-156/ADR 0066 deleted `/acs:create-spec`
  (`plugins/acs/CHANGELOG.md`'s `## [0.4.6]` "Removed"/"Changed" entries) — this
  bullet records what shipped in v0.4.5, not current capability. The
  advisory→blocking promotion for the other 8 producer verifiers and
  `formats.design_template` remain live (the former now lives in
  `code-verifier`'s audience-style dimension).
- **Epic: onboarding polish** — `/acs:setup` guided flows, repo-detection
  heuristics, template gallery for descriptions. **Includes discoverability:** a
  read-only skill index / next-step advisor (e.g. `/acs:help`) listing available
  skills and the current ticket's next pipeline step from workspace state —
  distinct from the `/acs:setup` flow work above but sequenced in the same epic.
  Maps to the acs Could-have "Discoverability" feature (`prd.md`). The
  fresh-init configuration-completeness fix — actively offering every
  user-configurable setting (G21) — ships in **v0.3.4** (M2.5); this epic
  layers the broader guided flows, repo-detection heuristics, and template
  gallery on top.
- **Epic: documentation site** — rendered architecture doc set + usage
  walkthroughs.
- **Epic: configurable doc-set storage location** *(superseded by ADR-0102,
  which removed the per-set path keys: documents are found through
  `CLAUDE.md` and the repo, not configured)* — each acs doc set
  (`prd`, `architecture`, `requirements`, `adr`, and future `standards`/`principles`/
  `quality`/`operations`) is independently relocatable to an external/absolute
  filesystem path outside the consumer repo via configuration; one doc-set
  storage-location config surface generalizes the per-set path keys; producer
  skills resolve the configured location and preserve a reviewable diff there. Same
  family as the per-set path-config work above. Maps to PRD extended G6 and the acs Could-have
  configurable-doc-set-storage-location feature.
- **Epic: invoker-scoped merge governance + out-of-band reconciliation (G26)** —
  scopes ADR-0028's approved-review mandate (m6) by invoker: agent-invoked merges
  keep the APPROVED requirement; human-invoked merges defer to the repo's own
  branch protection. Detects an out-of-band-merged PR whose ticket is still
  `in_review` and reconciles state (ticket→done, archive partition) instead of
  leaving it stranded, and surfaces bypass-rate as a new
  failure signal on the failure-mode/pipeline-health observability epic's
  view (below, this wave) — a direct tie-in with G19. Preserves ADR-0028's core safety
  guarantee (readiness gate + branch protection remain the two independent
  brakes); narrows ONLY the require-APPROVED-for-ALL fallback to
  require-APPROVED-for-AGENT, exactly the narrowing ADR-0028 line 47
  anticipates. Maps to PRD **G26** and the acs Could-have "Invoker-scoped merge
  governance + out-of-band reconciliation" feature. **Traces G26** (+ the
  Solo-developer and Tech-lead personas). The MECHANISM (a reliable
  invocation-source signal, out-of-band detection, reconciliation transport) is
  settled in this epic's design phase / an ADR update to 0028.
- **Epic: brownfield-adaptive coverage policy (G27)** — a configurable coverage
  policy — baseline ratchet (no regression + a new-code coverage target) or
  per-path targets — instead of only today's single repo-wide
  `tests.coverage` hard-fail; additive (no coverage-policy config set =
  today's single hard-fail, byte-identical). Natural companion to brownfield
  onboarding — a coverage baseline pairs naturally with brownfield readiness
  setup. Maps to PRD **G27** (extends G3, G6) and the acs Could-have
  "Brownfield-adaptive coverage policy" feature. **Traces G27** (+ the
  Tech-lead / brownfield-onboarding story). The MECHANISM (ratchet vs per-path,
  config key shape, baseline storage) is settled in this epic's design phase.
- **Epic: brownfield requirements extraction (G37)** — a new producer skill,
  `/acs:create-requirements` (create-* family, with greenfield/brownfield/amend
  modes like `create-prd`), reverse-engineers the
  living-requirements doc set from an existing codebase — the requirements-layer
  analog of create-prd's brownfield PRD mode and create-architecture's brownfield
  architecture mode. Full-codebase reverse-engineer with interactive-confirm;
  populates the **existing** `docs/requirements/*.md` per-feature-area format (the
  same files `/acs:docs-sync` writes — one requirements set); runs standalone (no hard
  PRD/architecture dependency) but is architecture-aware (uses the architecture
  container/component views to enumerate feature areas when present). Output is
  an **additive/opt-in DRAFT baseline** — every extracted requirement carries a
  code-evidence citation and is marked human-confirm-required; ungroundable areas
  are surfaced as open points, never invented (**C-22**). Natural companion to the
  M3 brownfield standardize-project epic (above) and the brownfield-adaptive
  coverage epic (G27, above) — completes the "reverse-engineer the doc set when
  adopting acs on an existing repo" story alongside create-prd (PRD),
  create-architecture (architecture), and standardize-project
  (standards/config/tooling). Maps to PRD **G37** and the new acs Could-have
  "Brownfield requirements extraction" feature. **Traces G37** (+ the
  Solo-developer / Tech-lead brownfield-onboarding personas). The MECHANISM
  (exact CLI flags, extraction algorithm, per-file section structure) is settled
  in this epic's design phase. **(Shipped in v0.4.4 — G37 epic MAR-142: MAR-143 #273, MAR-144 #274, MAR-145 #272.)** *(`/acs:create-requirements` was removed by [ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md): a repo's requirements set, when present, stays optional context, but acs no longer produces it.)*
- Semver stability promise for state-file schemas (migration notes per minor).
- **Epic: per-role model + effort configuration polish (up-front validation + docs)** — matures the already-shipped per-role model/effort capability (all four roles at the time — `planner`, `executor`, `verifier`, `coordinator` — plus `models.overrides.<skill>.<role>` in `.acs/settings.json`; `coordinator` was since retired from the contract and `planner` is inert since ADR 0092). (i) the init prompt itself — actively offering specific-version per-role model + per-role effort on a fresh init — ships in **v0.3.4** (see M2.5); this epic adds only the up-front validation and docs on top of it. (ii) Add up-front, fail-closed validation of supported model ids + effort values with a helpful error, replacing today's late spawn-time failure (effort values are validated fail-closed by the runtime gate as of MAR-516; model-id validation is still absent). (iii) Documentation: the settings reference + init walkthrough cover per-role model+effort and version pinning. Maps to PRD acs Should-have (per-role model + effort configuration bullet). Traces G7 (config surface) — the init-prompt completeness metric (G21) is delivered in v0.3.4. The MECHANISM (the supported-model/effort source-of-truth and the exact init UX) is settled in the implementing ticket's design/spec phase, mirroring this milestone's other epics.
- **Epic: guided architecture selection (curated catalog, select-not-author)** — a curated acs-shipped catalog of tech stacks, NFR templates, and architecture/design patterns — all FOUR categories — **pre-filtered/ranked** by the PRD + codebase, so `/acs:create-architecture` lets the user **select/refine** rather than author from scratch. Enhances the existing skill; **adds no new doc set**. Maps to PRD **G18** and the acs Should-have "Guided architecture selection" feature. **Traces G18 (+ the Tech-lead persona).** The MECHANISM (catalog source-of-truth, ranking heuristics, selection UX) is settled in this epic's design phase, mirroring this milestone's other deferrals.
- **Epic: failure-mode / pipeline-health observability** — a failure-signal view:
  verifier cap-hits, gate-block counts, coverage hard-fail incidents, stale locks,
  and abandoned/handed-off tickets — read-only from existing workspace artifacts.
  It was to extend the `acs:metrics`/`acs:usage` dashboard surfaces; those were
  removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md), so the MECHANISM — including whether acs renders
  anything at all — is open, settled in this epic's design/spec phase. Alongside
  the verify-&-operate epic (Wave 1). Maps to PRD **G19** and the acs Should-have
  "Failure-mode / pipeline-health observability" feature. **Traces G19.**
- **Epic: skill-quality coverage closeout (behavioral evals for dashboards +
  orphaned-agent cleanup)** — closes two gaps in G8's "100% skill quality
  coverage" claim: (i) extends the eval harness (E1) with **behavioral
  (artifact-level)** evals for `handoff`, which today has only trigger-level
  coverage (`s04_skill_triggers.py` / E1.2) — the `metrics` and `usage`
  dashboard skills it also named were removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md); (ii) retires
  the 6 orphaned apply-work planner/verifier agent files (`create-pr-planner.md`,
  `create-pr-verifier.md`, `create-ticket-planner.md`, `create-ticket-verifier.md`,
  `merge-pr-planner.md`, `merge-pr-verifier.md` — MAR-62) so agent-file count on
  disk equals reachable-agent count (today 46 vs 46 reachable). **(ii) is
  DONE** — ADR-0092 deleted those six and made each skill declare the roles
  it owns. Maps to PRD **G8**
  (both metric clauses). **Traces G8.** **Broadened scope (G31):** the same epic
  extends the eval harness to **all** currently-uncovered acs skills — not only
  `handoff` — adding behavioral (artifact-level) scenarios for the
  three product-producer skills (`create-prd`, `create-architecture`,
  `create-tech-design`) and for `create-pr`, `merge-pr`, `ship`,
  and reports a **per-plugin behavioral-coverage ratio** (skills-with-a-runnable-
  behavioral-scenario / total-skills), tracked release over release toward the
  100%-within-2-releases target. Maps to PRD **G31** (extends G8). **Traces G31.**
- **Epic: marketplace catalog growth & quality bar** — promotes "additional
  marketplace plugins" from the icebox into a committed, documented onboarding
  path: a new plugin is added to the catalog through a gated checklist (manifest
  entry, `marketplace.json` registration, namespace-isolation check, trigger-eval
  baseline, README), and every catalog plugin (today: acs; tabp retired) is checked
  against the shared quality bar. Maps to PRD **G20** and the marketplace-level
  Vision framing. **Traces G20.** The MECHANISM (exact checklist tooling, whether
  scripted or documentation-only) is settled in this epic's design/spec phase.
  **Broadened scope (G32):** the same epic makes the quality bar a **recurring
  per-release obligation**, not only a one-time onboarding checklist — every
  catalog plugin's trigger/routing eval (100% of its skills), namespace-isolation
  eval (for any non-acs plugin), and paid-suite pre-release gate are re-checked
  every release, with 0 released versions cut on a failing eval suite. Maps to
  PRD **G32** (extends G20). **Traces G32.**
- **Epic: workflow-gap promotions (AI-native operating model follow-through)**
  — four items, **in no committed order** (consistent with Wave 4's
  open-ended framing):
  1. **Team-shared delivery state promoted to a P0 team prerequisite**, with
     tracker-first (**G11**) recorded as the sanctioned interim team protocol
     until **G23** (Team-shared delivery state, post-GA — M8) / **G24** (Wave 4, v0.4.6+, above) ship. Maps to PRD's
     workflow-gap-promotions Should-have. **Traces G23, G24, G11.**
  2. **Team-mode init option (CODEOWNERS scaffolding)** — a `/acs:setup`
     option scaffolding CODEOWNERS mirroring the repo's load-bearing paths
     (auth, payments, migrations, public API) + docs-path ownership; role
     gates live at the forge (**C-19**), not in acs. This said
     `high_stakes_paths` until ADR-0095 retired that setting with the stakes
     axis; where the path list comes from is settled in the design phase. Maps to
     PRD **G12, G24**. The MECHANISM (CODEOWNERS template, path-to-owner
     mapping) is settled in this epic's design phase.
  3. **Design sign-off surface** — publish approved `design.md` (for a
     change the user designs with `/acs:create-tech-design`; no ticket flag
     since ADR-0139) to a shared reviewable surface (tracker issue or
     docs PR) for Principal AI Platform sign-off, closing today's
     machine-local role-separation gap. *(Partly delivered by ADR-0135: the
     design is `tech-design.md` in the Design folder, and its sign-off is
     recorded in it with `/acs:set-doc-status approved`.)* Maps to PRD's workflow-gap-promotions
     Should-have + **G10**. The MECHANISM (which surface, transport) is
     settled in this epic's design phase.
  4. **code-planner user-confirmed stakes-bump** *(RETIRED — ADR-0095)* —
     this item let the plan's author propose a user-confirmed bump to the
     ticket's `stakes` on discovering a high-stakes surface. There is no
     `stakes` field to bump, and the discovery it was built around is now the
     judgement itself: `/acs:ship` reads the same plan and puts the ticket on
     `standard` or `complex` outright. No replacement is needed.

#### Sequence & exit

```
M2.6 (v0.3.5–v0.3.7) ─▶ Wave 1 (v0.3.8, shipped) ─▶ Wave 2 (v0.4.0, shipped) ─▶ e2e integrity (v0.4.1, shipped) ─▶ Wave 3 — release versions (v0.4.2, shipped) ─▶ Wave 4 (v0.4.6+)
```

Wave 1 shipped as v0.3.8 on the v0.3.x patch line, Wave 2 shipped as v0.4.0, and
the e2e-integrity epic shipped as v0.4.1; Wave 3's release-versions half shipped as v0.4.2, the generated-doc-quality epic (G36) shipped as v0.4.3, the brownfield requirements-extraction epic (G37) shipped as v0.4.4, and Wave 4 (v0.4.6+) queues on the v0.4.x line; team-shared delivery state (G23) is deferred to a post-GA milestone (M8). Wave 4's internal epic
order is not committed.

### M4 — v0.5.0 *(tentative — sequenced after the v0.4.x waves ship)*

**Re-scoped (this amendment):** M4 is no longer solely a full-pipeline Codex CLI
port. Its **LEAD epic is now the headless unattended runner (G34)** — the
AI-native operating model's canonical unattended execution mode — and the
Codex CLI work **re-scopes in intent** to **triggering the runner + light
authoring skills** rather than a full reflection-cycle port, consistent with
the documented Codex-platform constraints below. Maps to PRD **G34** (extends
G6, G30), the **C-18** safety invariant, extended **G6** (runtime
portability), and the acs Should-have **Headless unattended runner** feature
plus the Could-have **Multi-runtime support — OpenAI Codex CLI**
feature ([`prd.md`](prd.md#features-moscow)). Reverses the prior acs
"non-Claude-Code runtimes" Won't-have (Reversal note MAR-2) — Codex remains a
supported runtime, now triggered via the runner rather than ported wholesale.

**Priority & sequencing — tentative, behind the committed roadmap.** This is a
**Should-have**, scheduled **after the v0.4.x waves ship**, with a tentative
version home at **v0.5.0**. Nothing in the v0.3.0 or v0.4.x line depends on it, and it
does not compete with the v0.4.x-wave epics (Standards & Principles — v0.4.0;
Org enforcement — v0.4.6+) for capacity — it is not started,
designed, or ticketed until the v0.4.x waves are out. **An early throwaway spike is
permitted as dogfooding outside this committed scope** (does not pull the epic
forward). A first prior Codex attempt (PR #134, MAR-5) was rejected for not
matching the official Codex platform; the eventual epic must be re-scoped from
scratch against the documented Codex primitives (see the Correction note in
[`runtime-coupling-inventory.md`](../architecture/lld/acs/MAR-4/runtime-coupling-inventory.md)).

- **Epic: headless unattended runner (LEAD, G34).** Deliver the canonical
  **unattended execution mode** — mechanically an **autonomous `/acs:ship`**
  (Agent SDK or CI-runner host), triggerable from a **tracker label / chat /
  CLI**. Governed by the **C-18 safety invariant**: unattended execution
  **always** runs the `complex` delivery path — no configuration and no
  plan-based judgement can put it on a cheap path — and **always stops before
  `/merge-pr`**.
  **Validation:** ≥ 1 real runner-triggered `/acs:ship` run on the dogfood
  repo within 1 release of the capability shipping (the G34 metric). Maps to
  PRD **G34** and the acs Should-have "Headless unattended runner" feature.
  **The MECHANISM** (SDK vs CI-runner host, trigger transport, auth) is
  **deferred to this epic's design phase**.
- **Epic: Codex CLI trigger + light authoring skills (re-scoped from a
  full-pipeline port).** Make the headless runner **triggerable from Codex
  CLI**, and give Codex CLI a set of **light authoring skills** (not the full
  reflection-cycle protocol), consistent with the documented Codex-platform
  constraints: Codex exposes **no skill-invocation hook matcher and no
  `SessionEnd` event**, its `PreToolUse` is a **guardrail rather than a
  complete enforcement boundary**, and its subagent model (explicit-spawn,
  custom-agent TOML format) differs from the coordinator-driven reflection
  cycle — so a genuine runtime divergence, not a thin shim (see
  [`runtime-coupling-inventory.md`](../architecture/lld/acs/MAR-4/runtime-coupling-inventory.md)
  lines 13-14, 53-54, 128-131). Preserve the **full audit trail**; gate
  integrity stays **best-effort by default, non-bypassable only via
  org-managed (`requirements.toml`) hooks**. **Validation (extended G6):**
  publish an end-to-end run with **0 lost audit-trail artifacts** and **0 gate
  escapes under managed-hook enforcement**, within 1 release of the capability
  shipping. Maps to PRD extended **G6** and the acs Could-have "Multi-runtime
  support — OpenAI Codex CLI" feature.

**Deferral:** the MECHANISM for both epics (the hook-gating / subagent-protocol /
dispatch mapping, which gates are native vs shimmed on Codex CLI, the runner's
trigger transport and host) is deferred to each epic's own dedicated design
phase / an ADR; each requires its own `/acs:create-tech-design` run before
implementation. Mirrors the Notion/remote-docs and org-policy deferrals.

**Implementation note:** this is a future epic pending design — this entry defines what
to deliver and its scope boundary; the design and implementation tickets carry the build.

### M5 — v0.6.0 *(tentative — sequenced after v0.5.0)*

Maps to PRD extended G6 and the acs Could-have pluggable-remote-docs-backend feature.

Deliver a pluggable docs backend for acs, mirroring the `tracker.provider` precedent:

- **`local` backend (filesystem, default)** — current behavior, unchanged; supports
  external/absolute paths (delivered in M3 Wave 4 — v0.4.6+ above).
- **`notion` backend (first remote provider)** — Notion as the system of record or
  sync target; two configurable modes per backend:
  - **Publish/mirror** — repo stays source of truth, the docs-only PR is preserved,
    content synced to Notion for reading.
  - **Authoritative-remote** — Notion is the system of record, no repo copy,
    review/audit happens in Notion.
- Auth via external CLI/integration; **no secrets in settings** (consistent with the
  `tracker.provider` precedent and the Safety NFR).

**Deferral:** the MECHANISM — Notion API/auth, markdown→Notion-blocks mapping, PR-less
vs sync delivery, per-mode review/audit implementation — is deferred to this epic's
dedicated design phase. This epic requires its own `/acs:create-tech-design` run before
implementation begins. Non-Notion remote providers (Confluence, Google Docs, SharePoint)
are Won't-have now; they may be considered as future extensions after this epic ships.

**Implementation note:** this is a future epic pending design — this milestone entry
defines what to deliver and its scope boundary; the design and implementation tickets
carry the build work.

### M6 — v0.7.0 *(tentative — sequenced after v0.6.0)*

Three epics, each tracing an existing goal and deferring its mechanism to its own
design phase, mirroring the M3 epic deferrals:

- **Epic: Non-GitHub (GitLab/Bitbucket) forges.** Extends the tracker import/sync +
  PR flow to GitLab/Bitbucket in addition to GitHub — tracker import, two-way sync, and
  the PR/MR flow target the additional forges. Maps to the PRD acs Could-have
  "Non-GitHub forges (GitLab/Bitbucket) support" and the MAR-71 Reversal note (Out of
  scope). Traces the Two-way tracker sync Should-have goals (`prd.md`) + extended **G6**.
  **Deferral:** the MECHANISM (forge API/auth mapping, MR-vs-PR semantics) is deferred
  to this epic's design phase, mirroring the Notion/multi-runtime deferrals.
- **Epic: Scheduled background tracker-sync routines.** Promoted from the icebox —
  periodic, unattended tracker sync (vs today's on-demand sync) for a team on a shared
  repo. Maps to the existing PRD Could-have (`prd.md`, "Scheduled background tracker
  sync"). Traces the "team on a shared repo" persona / Epic E2.
- **Epic: Cross-machine handoff via shared workspace.** Promoted from the icebox —
  resuming a ticket from a different machine using the shared/external workspace
  location. Maps to the existing PRD Could-have (`prd.md`, "cross-machine handoff
  (shared workspace)"). Traces **G2** (resumability) / the shared-repo persona.

**Implementation note:** this is a future milestone pending design — this entry defines
what to deliver and its scope boundary for all three epics; the design and
implementation tickets carry the build work for each.

### M7 — GA (v1.0) *(future — no committed epics yet)*

GA/v1.0 is a later milestone; its epics are not yet committed and will be defined once
the pre-GA bucket (v0.4.0–v0.7.0) ships.

### M8 — post-GA (v1.x) *(future — deferred past GA)*

Post-GA milestone: capabilities intentionally sequenced AFTER GA v1.0. GA/v1.0
ships without these; they are committed work, not on the road to v1.0.

#### Team-shared delivery state — post-GA (G23)

Delivers PRD **G23** (team-shared delivery state). G23 builds on the G22
tracker sync shipped in M2.6.

- **Epic: team-shared delivery state (G23)** — a configurable shared workspace (or a
  shared allocation authority / tracker-issued identity) so a team on one repo shares
  tickets/ids/locks/index with **0 cross-engineer id collisions** and
  cross-engineer lock visibility. Builds on Epic E2 (tracker-sync depth) and
  generalizes the M6 "cross-machine handoff (shared workspace)" Could-have from
  *handoff* (one engineer, different machines) to *concurrent team delivery* (multiple
  engineers, same repo, at once). Maps to PRD **G23** and the acs Could-have
  "Team-shared delivery state" feature. **Traces G23** (+ the Team-on-a-shared-repo
  persona). The MECHANISM (shared-mount vs synced workspace vs tracker-as-id-authority
  vs a shared counter service; how locks federate) is settled in this epic's design
  phase / an ADR, consistent with how this milestone's other epics defer mechanism.

## tabp plugin track *(RETIRED — superseded by an external consumer product; see the `prd.md` MAR-97 Reversal note)*

tabp was built and run as a **team demo** of talent screening; it is no longer
used. Its CV-screening capability is superseded by the external commercial
consumer product acs now delivers as a consumer repo (see `prd.md` **G30**,
**C-16**). What was T-M1 (screen-cvs) and T-M2 (tabp upgrade) is retired in
lockstep with the retired `prd.md` tabp feature — no tabp milestone is part of
the committed delivery sequence.

- **T-M1 — screen-cvs** *(was: URGENT — next milestone)* — retired. Full scope
  (JD parsing, evidence-based scoring, weighted match score, band +
  recommendation, output artifacts, fairness guardrails, batch fan-out, input
  handling) and its success-exit metrics (T1-T5) are preserved in this file's
  git history as of the MAR-97 amendment commit and in `prd.md`'s retired tabp
  success-metrics table (frozen, not deleted).
- **T-M2 — tabp upgrade** *(was: core capabilities shipped; follow-on epic
  remained for the rest)* — retired. The shipped capabilities (tabp
  `settings.json`, `.tabp/` workspace state, `/tabp:usage`, resumable runs,
  verifier-as-gate) and the follow-on-epic remainder (rich Claude artifact,
  recruiter sign-off UX, Claude Cowork-runtime verification) are preserved in
  git history and in `prd.md`'s retired tabp feature stub; none of the
  remaining items carry forward as committed work.

**Physical removal — done (2026-09-16).** The follow-up delivery ticket this
amendment recommended has been executed: `plugins/tabp/**`, the tabp
behavioural eval subtree, `tests/tabp/`, the tabp `marketplace.json` entry,
`docs/requirements/functional/tabp.md` and the two tabp LLD flow docs are
deleted, and the tabp sections of `docs/architecture/hld/*` and
`docs/architecture/lld/contracts.md` are removed. The active catalog is one
plugin, `acs`. What deliberately stays: this roadmap's and `prd.md`'s tabp
sections as the frozen historical record, and ADRs 0023-0027, re-statused
**Superseded** — an ADR records what was decided and why at a point in time,
and two of them justify divergences later decisions still refer to.

### acs M-future — Notion/remote-docs backend

→ Scheduled as **M5 — v0.6.0** (see above); content relocated there, not duplicated.

### acs M-future — Multi-runtime support (OpenAI Codex CLI)

→ Scheduled as **M4 — v0.5.0** (see above); content relocated there, not duplicated.

## Later / icebox

Additional marketplace plugins beyond acs (candidate future plugin
capabilities, not yet scoped; tabp retired). **Note:** the marketplace-level *growth-path and
quality-bar* goal itself is no longer in the icebox — it is scheduled as the
"Epic: marketplace catalog growth & quality bar" in **M3 Wave 4 (v0.4.6+)** (see
above, traces PRD **G20**); what remains in the icebox is only the open-ended "what
additional plugins might exist" question.
