# PRD — GMS Marketplace

> Bootstrapped as the dogfood baseline, derived from the requirements set
> (`docs/requirements/`) and the implemented plugin. Amendments go through
> `/acs:create-prd` re-runs — each amendment is delivered as its own
> PR through `/acs:create-pr "<prompt>"` (ADR-0127). This PRD covers the GMS Marketplace product and its plugin features
> (acs, active; tabp, retired — see the MAR-97 Reversal note in Out of scope;
> and future plugins); each plugin is a distinct capability delivered and
> updated through one marketplace.

## Vision

The GMS Marketplace is a curated catalog of Global Mind Solution Claude plugins,
each plugin a distinct team capability — coding delivery today, with future
capabilities added through a documented, gated onboarding path (see **G20**) —
delivered and kept current through one marketplace. Teams adopt exactly the
plugins they need; the marketplace ensures versioning, discoverability, and
consistent quality across all plugins. The catalog grows through that gated
onboarding path, and every catalog plugin meets a shared quality bar
(trigger-eval baseline + namespace isolation) — see **G20**.

acs's primary near-term consumer, alongside this repo's own dogfooding, is an
**external commercial consumer product** (an agentic hiring SaaS) delivered
*using* acs: acs runs the same gated pipeline against that product's codebase
as it does against this one. That consumer product is **not a marketplace
plugin** — it is a consumer of acs like any other repo, not a catalog entry —
see **G30** and the Out-of-scope external-consumer-product scope-clarity note.

The **acs** feature delivers: every software change — from product definition to
merged PR — driven through one auditable, resumable, hook-enforced agentic
pipeline, on any consumer repository, with the human owning **requirement
decisions**. Merge is **gated, not ungoverned**: `/acs:merge-pr` is invocable by the
user *or* an authorized agent/model, and a merge happens only when the readiness gate
(CI, approvals, conflicts, protections) **and** the repo's branch protection pass, by
whoever invokes — failures are report-only and every attempt is audited;
agent-invoked merges additionally require an **approved** review, **scoped by
invoker**: the approved-review mandate applies to agent-invoked merges only, while
human-invoked merges defer to the repo's own branch protection, and an out-of-band
merge is **reconciled, not stranded** (see **G26**). `/acs:ship` still
deliberately stops at create-pr so a reviewer sees the PR before merge. acs **meets
teams where they are**: when a team has no PRD/roadmap/architecture and its PO works
only in a remote tracker, the pipeline runs **tracker-first** — the tracker issue
(description + acceptance criteria) governs as the requirement source of truth and the
**same gates** (TDD, coverage, review, audit, merge readiness) still apply; no PRD is
required to deliver, and none is ever auto-authored without opt-in.

## Problem

GMS teams need a single curated source of vetted, versioned Claude plugins that
each solve a distinct team problem — coding delivery via acs today — instead
of ad-hoc one-off tools with no shared versioning, quality bar, or
discoverability. Future problem domains are added through the catalog's
documented, gated onboarding path and quality bar (**G20**), not by
proliferating one-off tools outside the marketplace.

**acs feature problem:** Agentic coding today loses state between sessions, skips steps when the model
forgets, mixes planning with implementation in one context, and leaves no
audit trail of what was decided, built, verified, and why. Teams cannot trust
a pipeline whose ordering depends on model goodwill, and cannot resume or
parallelize work that lives in a conversation window. Many teams, moreover,
never produce a PRD/roadmap/architecture at all — their PO authors requirements
only in a remote tracker (e.g. GitHub Projects) and may not know how to create the upstream
docs. A pipeline that **requires** a PRD to start locks those teams out; they
need to deliver tracker-defined work through the same gates without first
authoring product docs they do not have.

Today the pipeline runs the full plan-execute-verify ladder (create-ticket →
[create-design] → code → [test] → docs-sync → create-pr → merge-pr) on **every** ticket
regardless of size. An over-engineering audit found that a trivial one-line ticket
pays ~5 coordinators + ~15 subagent spawns (~20 fresh model contexts), so simple,
supervised changes cost disproportionate wall-clock time and token/cost. The rigor
that is the product is right for unattended and complex work, but is double-paid on
interactive simple work where a human is already the reviewer. Rigor is scaled today
by design-significance (the `needs_design` flag — since removed: a ticket carries no
design flag and the user runs `/acs:create-tech-design` when they want one,
[ADR 0139](../architecture/adr/0139-tickets-carry-no-design-flag.md)) but never by
implementation size or supervision level. The residual problem is WHEN rigor is chosen: a classification
fixed at create-ticket is made before anyone has read the code, so it can be
**wrong for what the change turns out to be** — a cheap ticket can touch a
high-stakes surface (auth, migrations, money paths) that was not visible from
the request. The pipeline therefore needs to decide rigor **from the
implementation plan** — the first artifact that names the files, the tests and
the surfaces — rather than guess early and then re-decide in flight on a stale
create-time assumption.

**tabp feature problem — *(RETIRED — superseded by an external consumer product; see the MAR-97 Reversal note in Out of scope)*:** Manual CV-vs-JD screening is slow, inconsistent, and hard to audit for
fairness — hiring managers cannot reproduce scoring decisions or demonstrate
that protected characteristics played no role. tabp was a team-demo answer to
this problem; it is retired, and the problem is now addressed by the external
consumer product, not by a marketplace plugin.

**acs team-scale problem:** acs's durable delivery state (ticket ids, the tickets
index, locks, clarification ledgers) lives in a **per-user local
workspace**, while the repo id/prefix a workspace resolves to is shared (derived from
the git remote). A team of engineers working the same repo therefore computes the
**same** ticket prefix but writes to **separate, unsynced local workspaces**: ticket-id
allocation collides across engineers (two engineers can independently mint the same
ticket id), there is no shared visibility into which teammate holds the lock on an
in-progress ticket, and observability stays per-person rather than team-wide.
Beyond delivery state, the settings cascade has no org- or department-level source
today (only user → project → local) — a team-shared *non-enforcement* default (models,
tracker, doc paths, formats) or a shared-workspace convention can only be distributed
by hand-copying the committed project file to every repo, and org-wide policy
enforcement (G12) does not yet cover this defaults/distribution half.

**acs merge-gate-friction problem:** ADR-0028's mitigation **m6** requires an
**APPROVED review for every** `/acs:merge-pr` merge, implemented as the conservative
**require-APPROVED-for-all** fallback because the coordinator cannot reliably tell an
agent invocation from a direct human one. On a solo-author repo whose own branch
protection requires zero reviews, GitHub forbids self-approval, so a solo author can
never satisfy m6 and therefore cannot use `/acs:merge-pr` at all — the sanctioned merge
path is a phantom gate for exactly the users most likely to run it. The observed
consequence is PRs merged **out-of-band** directly on GitHub, bypassing
`/acs:merge-pr`; each such merge strands the ticket at `in_review` (never archived, no
tracker-Status→Done transition), and today there is no visibility
into how often merges bypass the sanctioned path.

**acs brownfield-coverage problem:** the single repo-wide `tests.coverage`
hard-fail (default 90) is blunt on a legacy codebase already below that bar — it either
blocks all delivery until a large backfill lands or forces lowering the bar globally,
and neither option ratchets new code upward while tolerating pre-existing legacy debt.

## Target users & personas

| Persona | Need |
|---------|------|
| **Solo developer** | Ship features end-to-end with one command (`/acs:ship`), trust the gates instead of self-discipline, resume after any interruption. |
| **Tech lead** | Enforce a delivery process (design gates, TDD, review dimensions, PR size) uniformly across repos and teammates; inspect any ticket's full audit trail. |
| **Team on a shared repo** | Parallel tickets in worktrees without state collisions; team-shared settings; tracker sync to GitHub Projects; shared ticket/id/lock state across engineers (not just worktrees on one machine), so no cross-engineer id collisions and every teammate can see who holds an in-progress ticket's lock. |
| **Team with a tracker-only PO** | Deliver requirements that live only in a remote tracker (GitHub Projects), with no PRD/roadmap/architecture and no need to author one — the tracker issue governs, and the full gated pipeline (TDD, coverage, review, audit) still applies. |
| **Org / Platform admin (Security/Compliance owner)** | Apply organization-wide enforcement policy — required convention checks, security gates, standards/conventions floors — across *all* of the org's repos, cascading through **department** and project layers (most-specific-wins, floors compose down, never loosen); guarantee repos cannot silently loosen or self-exempt from a mandate; see which layer each effective rule came from and who can change it (provenance/audit); ALSO distribute org- and department-wide shared, overridable defaults (models, tracker, doc paths, formats) and a shared/central workspace convention to all org repos, without hand-duplicating settings per repo; consume/maintain **shared, versioned/pinned context doc sets** (standards, principles) at the org/department level, with drift and provenance surfaced to consuming projects. |

*(Retired: the TABP recruiter / hiring team persona is removed — tabp is retired; see the MAR-97 Reversal note in Out of scope.)*

### AI-native operating model (personas extension)

This subsection extends the persona table above with **how the personas above
operate the pipeline day to day** on an AI-native team: roles are framed as
**decision rights over the conformance chain**, not headcount or job titles
(see **C-19**). **AI reflection loops (per-skill writer and judge subagents) do the labor; humans
own the decisions and gates** — the pipeline's existing gate/review model
(Vision; Verifier-as-gate NFR) is the mechanism, the seats below are who holds
each decision right.

**Operating rule (governs all seats):** **work-in-progress (WIP) is capped by
human review bandwidth** — a team runs only as many parallel worktree
pipelines as its humans can actually review (PR review, design sign-off,
merge-pr judgment), never more just because the AI capacity exists. This is
the load-bearing constraint the five seats below orbit.

**Five seats**, instantiated per product team on the org structure (**G23**,
**G24**), plus one rotation hat:

| Seat | Owns (decision rights) | Operates (skills) |
|------|------------------------|--------------------|
| **Product Manager (PdM)** | PRD / roadmap / feature and ticket requirements; clarification answers | `/acs:create-prd`, `/acs:analyze-requirements` run on its own (Discovery: a feature's analysis, no ticket needed — [ADR-0129](../architecture/adr/0129-discovery-design-development-regroup.md)), `/acs:create-ticket`, `/acs:set-doc-status` (approving the PRD, roadmap and feature analyses — [ADR-0130](../architecture/adr/0130-prd-versions-and-set-doc-status.md)) |
| **Principal AI Platform** | Architecture sign-off; design sign-off; standards/principles; platform + org policy — at a **declared capacity split** (a per-team-declared attribute of this role, not a number this PRD fixes) | `/acs:create-architecture`, `/acs:set-doc-status` (approving the HLD and each feature's LLD), the principles and standards docs (hand-written), org-policy configuration |
| **AI Product Builder** ×N | Code/docs/PR/merge execution judgment within the gated pipeline; runs **parallel worktree pipelines**; subject to a **cross-review quota** (a per-team policy knob — see **C-3**; the normative rule is WIP capped by human review bandwidth, above) | `/acs:code`, `/acs:docs-sync`, `/acs:create-pr`, `/acs:merge-pr`, `/acs:ship`, `/acs:handoff` |
| **AI Quality & Evals Engineer** *(renamed from "AI QA")* | The verification **system**: eval suites, e2e config, coverage policy, verifier efficacy, failure-mode dashboards | `/acs:run-e2e-tests`, the test strategy and coverage policy (hand-written), eval-harness maintenance, failure-observability panels |
| **Ops/Release** *(a rotation hat, not a seat)* | Release cut; operations runbooks | `/acs:release` (**G17**); the operations runbooks (hand-written) |

A seat operates the **entry point**, not a leg behind it. Both umbrellas the
design-phase entry-point fold (ADR 0091) created are gone: `/acs:create-docs`,
into which ADR 0094 folded the four doc-set legs, was removed by
[ADR 0124](../architecture/adr/0124-remove-create-docs.md), and the two
project-scaffold legs behind `/acs:project` were removed with it by
[ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md): a greenfield scaffold is ordinary ticket work.
The quality, operations, principles and standards docs are written and kept
by the seat that owns them, by hand; the skills that read them find them
where the repo keeps them. The ownership this table assigns is unchanged —
what changed is that three seats now own those documents directly rather
than through a skill.

Each seat maps to skills it operates and decisions it owns; no seat's decision
right duplicates another's. **Traces G33, G35** (below).

## Goals & success metrics

### acs feature — goals & success metrics

| Goal | Measurable success metric |
|------|---------------------------|
| G1 — Gated pipeline integrity | 0 instances of a skill running with an unmet predecessor (gate escapes); every blocked attempt produces an actionable message. First validated 2026-06-13 (acs v0.1.2, M2-0 spike): 0 gate escapes; gate advanced exactly one step at each of init → create-ticket → create-spec → code → create-pr. |
| G2 — Resumability | 100% of interrupted/handed-off tickets resumable from workspace state alone in a fresh session (no conversation history needed). First validated 2026-06-13 (acs v0.1.2, M2-0 spike): resumed from the code step in a fresh session using workspace state alone. |
| G3 — Quality via reflection | ≥ 90% of `/code` runs reach zero verifier findings within the 3-iteration cap; coverage target met or hard-failed (never silently waived) — the target may be a configurable policy (single repo-wide OR baseline-ratchet/per-path), still fail-closed, never silently waived (see **G27**). |
| G4 — Reviewable delivery | ≥ 80% of story/task PRs ≤ ~400 changed lines; every PR carries ticket trace, test plan, and findings. |
| G5 — Auditability | Every decision (clarification, assumption, finding, phase output) recoverable from the ticket partition; each step's timestamps, status and outcome recorded in the run ledger *(the tokens/time recorded per run, ticket, and repo are retired by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md), as the dollar-cost figure was by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md): acs records no usage)*. First measured 2026-06-13 (acs v0.1.2, M2-0 spike, 5 runs): ~$2.43 total, ~385k in / ~72k out tokens, ~1770 working-seconds, all recoverable from the partition. **Not comparable to post-MAR-1 figures**: that baseline was produced by the coordinator self-estimate mechanism MAR-1 replaced with real transcript/statusLine measurement (ADR 0082) — the self-estimate was subsequently measured as off by roughly two orders of magnitude on tokens, so the two are different metrics that happen to share a unit, not two points on one trend line. The ~$2.43 has no successor at all: ADR 0103 retired acs's dollar figure, and ADR 0104 retired the token and working-second figures too. |
| G6 — Portability | Works on any git repo with `python3` + `gh`; zero pip installs; nothing to set up before the first skill runs — every setting has a default, and `/acs:setup` is optional ([ADR 0105](../architecture/adr/0105-acs-runs-without-setup.md)). First validated 2026-06-13 (acs v0.1.2, M2-0 spike): clean install + `/acs:setup` in a throwaway repo, no Duplicate-hooks load failure. Each acs doc set (`prd`, `architecture`, `requirements`, `adr`, and future `standards`/`principles`/`quality`/`operations`) is independently relocatable to an external/absolute filesystem path via configuration; 100% of producer-skill runs preserve the per-backend reviewability + Git-audit guarantee (local/external-local = reviewable diff / repo PR; remote = backend-native review); 0 doc-set writes bypass the configured backend review path; measured per release. The acs pipeline is **runtime-portable**: the same gated pipeline (gating, TDD, coverage hard-fail, 15-dimension review, audit) runs on **≥ 2 supported runtimes** (Claude Code today + OpenAI Codex CLI). Gate-integrity strength is **runtime-dependent**: on Claude Code the pre-gate is non-bypassable (kernel `PreToolUse(Skill)` → exit 2); on Codex CLI — whose `PreToolUse` is documented as a guardrail rather than a complete enforcement boundary, which exposes **no skill-invocation matcher and no `SessionEnd` event**, and whose plugin hooks run only once user-trusted — gating is **best-effort by default**, with **non-bypassable enforcement available only via org-managed hooks** (`requirements.toml`). The second-runtime metric is **0 lost audit-trail artifacts** on a published end-to-end run, plus **0 gate escapes under managed-hook enforcement**, **validated within 1 release of the Codex CLI runtime capability shipping** (mirrors how G1/G2/G6 were first validated by the M2-0 spike). |
| G7 — Observability *(retired)* | *(Retired by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md): `/acs:metrics` and `/acs:usage` are removed and acs records no usage — tokens, spend and time are Claude Code's to report, and acs's own record is the run and step ledger. The goal as it stood:)* Dashboard renders the full panel set across the PM and usage views (throughput, pipeline funnel, time per step, coverage vs target, review iterations, lead/cycle time per ticket, token burn by role (with each role's token-share percentage of the ticket's and repo's total), usage by model, plus usage/delivery/issue/progress/deadline summaries) in ≤ 5 s for ≤ 50 tickets; reads only workspace artifacts; requires no network calls and no new config beyond `.acs/settings.json`; tokens and wall-clock time, no dollar figure. *(Status-line metric and dollar figures retired by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md) — acs no longer ships a status line. It had shipped: in-session status lines preserved 100% of Claude Code's default status-line fields and added acs state on top (zero default fields lost), rendered in < 100 ms per refresh, and never crashed — any failure fell back to a valid line; status-line refinement delivered in E3.4, verified live in-session.)* |
| G8 — Skill quality coverage | Structure, gating, and routing covered for 100% of the **32** skills (free, every PR); the routing suite (`plugins/acs/evals/routing/`, 307 `claude plugin eval` cases) gives 32-skill routing coverage, every shipped skill — at least ten phrasings for each of the 28 skills a user reaches by description, one of them borrowing a neighbouring skill's vocabulary, plus four requests answered in prose that must fire no skill — and the release gate judges it per skill and per suite ([ADR 0107](../architecture/adr/0107-routing-gated-by-skill-not-by-prompt.md), [ADR 0111](../architecture/adr/0111-routing-gate-ten-phrasings-ten-runs.md)). The four internal legs — `/acs:code`'s delivery-path legs (ADR-0095) — are probed by explicit invocation plus a negative saying a description of the leg's subject must reach its ENTRY POINT; they are model-invocable like every other skill, because the entry point dispatches its legs with a real Skill call (the four doc-set legs were folded into `/acs:create-docs` by ADR 0094, and ADR 0124 removed that skill with its cases). The re-cut suite is authored and first measured by the next paid run (no new skill ships without ≥ a trigger eval); every critical-path skill has behavioral (artifact-level) eval coverage — including `handoff`, which today has only trigger-level coverage (s04) and is the named gap this metric requires closing (see roadmap M3; the `metrics` and `usage` dashboard skills it once named alongside were removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md)); **0 orphaned agent files on disk — agent-file count == reachable-agent count** (MET: 46 agent files vs 46 reachable; ADR-0092 deleted the 6 apply-work planner/verifier files orphaned per MAR-62, and a skill's roles are read from the agent files on disk by the `<skill>-<role>` naming convention, with no registry or per-skill manifest to drift from them — ADR-0109). |
| G9 — Enforceable conventions | The configured branch/PR/commit formats are enforceable as a required merge gate on the consumer repo, blocking non-exempt violating PRs even when they bypassed `/acs:create-pr` (escape hatch: the `acs-exempt` label / release-branch allowlist) — **narrowed (MAR-592, ADR 0106): the gate now enforces one rule, that the PR description names its ticket; the branch-name and commit-subject formats are held only by the optional local git hooks, and the title, description sections and `ACS` label are no longer checked**. MAR-9 (PR #50, pending merge) completes the consumer side of that escape hatch: a legitimate non-ticket exempt PR lands via the sanctioned `/acs:merge-pr --pr` path (same readiness + branch/worktree cleanup as the ticket path, no ticket/partition/tracker/archive; it refuses and redirects ticket-backed PRs), and `/acs:setup` (`setup_wizard.py apply`) wrote an idempotent `CLAUDE.md` acs-managed block that made the pipeline the *default* for in-repo agent sessions (steering changes through `/acs:ship` rather than ad-hoc PRs) — **removed (MAR-592): setup no longer writes into `CLAUDE.md`**; the required convention check is what holds a hand-made PR to naming its ticket. The gate itself is existence-proven by the live required-check ruleset on this repo's own `main` (ruleset 17602044, `active`; "Branch / PR / commit conventions" is a required status-check context). |
| G10 — Standards conformance & repo standardization | New design/code conforms to the principles + standards doc sets, verifier-checked: **100% of `/code` runs whose changeset touches a standards-governed area produce zero unwaived standards-conformance findings** (a violation is a blocking finding, never a silent pass), measured per release on the dogfood repo. *(Its second metric — `/acs:standardize-project` landing brownfield setup as exactly one additive PR — was retired with that skill by [ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md): setting up an existing repo is ordinary ticket work, the CI gates come from `/acs:setup`, and the principles and standards from `/acs:create-docs`.)* |
| G11 — Tracker-first delivery / graceful degradation | A repo with **no PRD/architecture** delivers a remote-tracker-defined ticket end-to-end through the **same gates** (TDD, coverage hard-fail, 15-dimension review, audit, merge readiness) with **zero gate escapes** and **zero "missing PRD" hard-blocks** — the absent upstream artifact makes only its own trace step N/A, never blocking the run. Target: **100% of tracker-first runs (PRD absent) complete without a missing-upstream hard-block AND with 0 gate escapes**, validated on **≥ 1 real PRD-less repo within 1 release of the capability shipping**; tracker-issue acceptance criteria are carried into the spec for **100%** of such runs. |
| G12 — Org-level enforceable policy | An organization can define enforcement policy (required convention checks, security gates, standards/conventions floors) once and have it apply as a **non-overridable floor** across all its repos, with repos able to tighten but not loosen it, exemptions granted only at the org layer, and every effective rule traceable to the layer it came from. Floors compose down the org → department → project hierarchy (tighten-only; exemptions at the owning layer) — see C-6. **Measurable success metric:** on a pilot org of **≥ 3 repos**, **100% of those repos enforce the org-mandated convention/security checks as required status checks with 0 repo-level self-exemptions of a mandated rule**, and a deliberately non-conforming PR in any pilot repo is **blocked from merge** — first validated within **1 release** of the org-policy capability shipping (mirrors how G1/G9 are validated by an observed live gate, e.g. ruleset 17602044, prd.md). |
| G13 — Enforceable e2e integrity | When the optional e2e merge gate is enabled on a consumer repo, **0 PRs merge with a red e2e suite** (the required e2e status check is a fail-closed merge brake, symmetric to the G9 convention gate and the G3 coverage hard-fail), AND **100% of specs whose changeset touches a user-facing / cross-component surface declare e2e impact** (the spec's Test plan states e2e impact or an explicit "no e2e impact" reason — the code-verifier blocks any declared-impact spec lacking matching e2e test diffs; no zero-findings verdict without a green e2e run). The opt-in invariant holds: a repo with `tests.e2e` unset has no e2e suite and no e2e gate. Measured per release on the dogfood repo (gate-enabled repos). Traces the Tech-lead persona. **First validated 2026-07-12 (MAR-127):** sub-metric (a) was then configured but **not yet wired** as a required check on this dogfood repo (no `acs-e2e.yml` under `.github/workflows/`, no `run-e2e.py` under `.acs/ci/`, and `gh api …/branches/main/protection --jq .required_status_checks.contexts` returned only `["Branch / PR / commit conventions"]` — `"E2E suite"` absent); as of **MAR-579** it is not configured either — this repo retired its in-repo per-ticket e2e gate, leaving `tests.e2e` unset, so by the opt-in invariant above it has **no e2e suite and no gate-enabled window** at all; PRs here are gated instead by the plugin's unit suite, the coverage hard-fail and the free pre-commit eval tier, with the acs-evals tier-1 deterministic golden suite — now **imported into this repository** at `evals/` — planned to become this repo's per-PR CI brake once a workflow is wired to run it (decided, not yet landed; `.github/workflows/` still carries no eval job), and paid measurement running at release cadence from that same suite. "0 red-e2e merges while gated" therefore holds **vacuously** here, not against a real population; non-vacuous measurement is deferred to a release measured on a gate-enabled repo. Sub-metric (b) reads **2/2 (100%)**: the enumerated user-facing-surface population since v0.4.0 — MAR-125 (E2E-1) and MAR-126 (E2E-2) — each declared e2e impact in every spec's Test plan, enforced by the code-verifier's existing e2e-impact dimension (no new mechanism); see `docs/quality/testing-strategy.md`'s "G13 e2e-integrity validation" section for the re-run procedure. |
| G14 — Complexity-adaptive delivery efficiency | A trivial, human-supervised ticket is delivered for substantially less wall-clock time and token/cost than the full pipeline. **Metric:** median wall-clock time AND median token/cost (measured as tokens since [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md) retired acs's dollar figure, and read from Claude Code's own usage reporting since [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md) retired acs's token recording) for a ticket on the `trivial` **delivery path** are each reduced **≥ 60%** vs the same ticket run through the full plan-execute-verify ladder, measured on the dogfood repo within **1 release** of the capability shipping. Read `trivial` lane for `trivial` path in figures recorded before ADR-0095: the cheap route is the same route, chosen from the plan rather than guessed at ticket time. |
| G15 — Cheap-path adoption | A meaningful share of tickets flow through the `trivial` and `small` delivery paths rather than the full ladder. **Metric:** **≥ 50%** of delivered tickets are judged onto `trivial` or `small` (vs `standard`/`complex`), measured per release on the dogfood repo from `pipeline-state.json`'s recorded `delivery_path`. ADR-0095 changed WHO decides and WHEN — /acs:ship, from `plan.md`, once — not what this measures, so figures recorded against the TRIVIAL/SMALL lanes remain comparable. |
| G16 — Rigor preserved where it matters (no regression) | Reducing process volume on simple work must not lower defect-catch. The verifier gates on **every delivery path** (autonomous-first); the cheap paths reduce the verify-iteration ceiling and the review's shape, never whether the verifier or the TDD/coverage gate runs. **Metric:** **0 regression** in the code verifier's defect-catch rate — the TDD/coverage gate's hard-fail behavior is 100% in force on every path, and the 16-dimension multi-lens review stays 100% on `complex`; measured by the existing eval harness (E1) showing no drop in verifier-caught findings per release vs the pre-feature baseline. |
| G17 — First-class release-version planning & one-command release cut | **100%** of roadmap versions carry an explicit version → milestone/epic mapping (every committed milestone resolves to exactly one release version, 0 orphan milestones), **AND** a release is cut in **1 command** producing an aggregated changelog/release notes from the merged tickets in that version, a version bump, a tag, and a GitHub release with **0 manual `release: cut vX.Y.Z` steps** — first validated by cutting **1** real acs release end-to-end within **1 release** of the capability shipping (mirrors how G1/G9/G11 are first validated by an observed live run). The cut is **settings-driven / consumer-general** — driven by a `.acs/settings.json` `release` block, with this marketplace configured as **profile #1** and a consumer product repo pointing at its own artifacts + CD (never marketplace-hardcoded); see **C-20**. **First validated 2026-07-13 (v0.4.2):** cut end-to-end through the settings-driven `/acs:release`; the archive-authoritative draft supplied release notes for 3 of 4 tickets that had no [Unreleased] entry (coverage 4 merged / 1 covered / 3 missing), defeating the v0.4.1 empty-notes bug live. |
| G18 — Guided architecture selection (select-not-author) | For a repo with a PRD present, `/acs:create-architecture` presents a **pre-filtered/ranked shortlist across all FOUR catalog categories** (techstack, NFR templates, architecture patterns, design patterns) such that **≥ 80%** of finalized architecture selections are **chosen or refined from the offered shortlist rather than authored from scratch**, and the top-ranked shortlist is **non-empty for 100%** of the four categories on a PRD-present run — measured per release on the dogfood repo within **1 release** of the capability shipping. |
| G19 — Failure-mode / pipeline-health observability | A tech lead can see verifier cap-hits, gate-block counts, coverage hard-fail incidents, stale locks, abandoned/handed-off tickets, and out-of-band-merge / bypass-rate signals (see **G26**) over time — not just success/throughput. **Metric:** the cap-hit rate and gate-block count are visible for **100%** of tickets in the workspace, rendered in **≤ 5 s** for ≤ 50 tickets, read-only from existing workspace artifacts (no new config) — measured per release on the dogfood repo within **1 release** of the capability shipping. Extends G7's observability goal with failure-signal coverage *(G7 is retired by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md), so there is no dashboard left to extend; this goal stands on its own and its mechanism is open)*. |
| G20 — Marketplace catalog growth & quality bar | The GMS Marketplace grows its plugin catalog through a documented, gated onboarding path while every catalog plugin meets a shared quality bar. **Metric:** a new plugin is added to the catalog through the documented path in **≤ 5 steps** (manifest entry, `marketplace.json` registration, namespace-isolation check, trigger-eval baseline, README), **AND 100%** of catalog plugins (currently 1: acs; tabp retired) pass the shared quality bar — a trigger eval baseline (mirrors G8's per-skill trigger-eval requirement) plus a verified namespace-isolation check (no cross-plugin prefix/token leakage, mirrors the tabp namespace rule, kept as a historical precedent) — measured per release. |
| G21 — Complete-configuration onboarding (init offers every user-configurable setting) | A fresh `/acs:setup` actively offers every user-configurable acs setting — no user-settable capability is reachable only by hand-editing `.acs/settings.json` — and per-role model (at specific version), per-role reasoning effort, and e2e are each explicitly offered. **Measurable success metric:** on a fresh init, **100% of user-configurable `settings.schema.json` keys are reachable via the interactive `/acs:setup` flow**, AND **per-role model (specific version, e.g. `claude-opus-4-8` / `claude-sonnet-5`), per-role reasoning effort, and e2e configuration are each explicitly offered** (not silently defaulted) — verified by a **fresh-init walkthrough on the dogfood repo within 1 release** of the capability shipping (mirrors how G1/G9/G11 are first validated by an observed live run). Extends **G7** (config-surface discoverability). Traces the **Solo-developer + Tech-lead personas**. **Superseded (MAR-592):** `/acs:setup` now configures only the conventions and the CI that enforces them; models, effort, e2e and every other setting keep a working default and are edited by hand in `.acs/settings.json`, so setup no longer offers them. |
| G22 — Complete tracker and PR metadata sync across the pipeline lifecycle | On a tracker-configured repo (provider `github`, a Project configured), **100%** of acs-opened PRs carry an assignee — **always the PR author (the authenticated `gh` user who runs the pipeline)**, so 0 PRs are ever left unassigned — plus the existing `Closes #<issue>` link, **AND 100%** of pipeline tickets show a GitHub Project **Status** matching their true pipeline stage across the full lifecycle (create → in-progress at create-ticket → **in-review at create-pr** → done at merge-pr), with **0 tickets left stale at "in-progress"** after their PR is open or after merge — first validated on **1** real end-to-end `/acs:ship` run within **1 release** of the capability shipping (mirrors how G1/G9/G11 are first validated by an observed live run). A field with no resolvable value is skipped as expected data, never a hard block (mirrors the create-ticket null-assignee rule). |
| G23 — Team-shared delivery state (no cross-engineer collisions) | Multiple engineers delivering on one repo share ticket/id/lock state so there are **0 duplicate ticket-id allocations across engineers** and **100% of active tickets are visible (with their lock holder) to every teammate** from shared state. **Metric (measurable at plan time):** on a **≥ 2-engineer, 1-repo pilot**, **0 id collisions** across **≥ 20 concurrently-allocated tickets AND** every in-progress ticket's lock holder is resolvable by a second engineer — first validated on **1 real 2-engineer concurrent run within 1 release** of the capability shipping (mirrors how G1/G9/G11 are first validated by an observed live run). Traces the **Team-on-a-shared-repo persona**. Reconciles with (does not duplicate) **G12**: G12 governs *policy floors* (what rules apply); G23 governs *shared delivery state* (tickets/ids/locks) — a distinct, narrower gap G12 does not cover. MECHANISM (shared vs synced workspace, tracker-as-id-authority vs a shared counter service, how locks federate) is deferred to the implementing epic's design phase. |
| G24 — Org-scale settings & workspace distribution (org → department → project cascade, additive, non-breaking) | An org distributes **shared non-enforcement defaults** (models, tracker, doc paths, formats) and a **shared/central workspace convention** to all its repos through a full **org → department → project** cascade above today's user → project → local chain — defaults resolve **most-specific-wins down the cascade** (org, then department, then project), so a repo can still override a *default* (distinct from a G12 *mandate* it cannot loosen). **Metric:** on a **pilot org with ≥ 2 departments and ≥ 3 projects**, **100%** of projects resolve org- and department-distributed defaults with **0 per-repo duplication**, and with **no org/dept source configured, resolution is byte-identical to today** (additive/non-breaking, mirrors C-6) — first validated within **1 release** of the capability shipping. **Extends G12** (the org/department layer) and the settings cascade — G12 stays the *mandate/floor* half (non-overridable), G24 is the *defaults/distribution* half (overridable); this amendment does not restate G12's enforcement floor. Traces the **Org/Platform-admin + Team-on-a-shared-repo personas**. MECHANISM (org/department source format, distribution transport) is deferred to the implementing epic's design phase. |
| G25 — Delivery-path judgement correctness | A ticket is verified at the rigor its actual content demands, not the rigor someone guessed from the request. **ADR-0095 moved where that is achieved.** The goal used to be met by CORRECTING a create-time lane in flight: a ticket that turned out to touch a higher-stakes surface was automatically escalated before the verify gate ran, upward-only and never silently reversed. It is now met by never making the guess — the path is judged after `/acs:create-impl-plan`, from the plan's own file map, test strategy and named surfaces, and recorded with the sentence that decided it. **Measurable success metric:** on the dogfood repo, within **1 release** of the capability shipping, **100% of tickets whose changeset touches a load-bearing surface were judged onto `standard` or `complex`** (0 cheap-path merges of a change that touched one), **AND 0 recorded paths were re-judged mid-run** — `record_delivery_path` refuses it, so a contradiction surfaces instead as the verifier's blocking `path audit` finding and a replan (`stop_reason: plan_superseded`). **Extends G16** with the *judgement* dimension: G16 keeps the per-path gate invariant, G25 adds that the path itself is the right one. Traces the **Solo-developer + Tech-lead personas**. Historical: the escalation form of this goal was First validated 2026-07-06 (MAR-109/MAR-110): a real trigger-(b) escalation fired on fixture ticket MAR-110 (`direction: "up"`, `trigger: "b"`, TRIVIAL→STANDARD, `confirmation_ref: null`), recorded at `/Users/ngdduc92/acs-workspace/globalmindsolution-gms-marketplace/MAR-110/code-state.json` `runs[-1].escalations[0]`; the ticket completed a verifier pass at the escalated STANDARD depth before results were presented; `/acs:metrics` `delivery_summary.escalations` read `events: 1, fast_lane_escalated: 1, silent_reversals: 0` on this repo. That mechanism is retired; the evidence is kept because it is what showed the guess needed correcting at all. |
| G26 — Invoker-scoped merge governance + out-of-band reconciliation | On a solo-author repo whose branch protection requires 0 reviews, **100% of human-invoked `/acs:merge-pr` runs complete without a phantom self-approval block** (the approved-review mandate applies to agent-invoked merges only; human-invoked merges defer to the repo's own branch protection), AND **100% of out-of-band-merged PRs whose ticket is still `in_review` are reconciled** (ticket→done, partition archived) rather than stranded — **0 stranded tickets** after an out-of-band merge — first validated on **1 real solo-author end-to-end run within 1 release** of the capability shipping (mirrors how G1/G9/G11 are first validated by an observed live run). Traces the **Solo-developer + Tech-lead personas**. Reconciles with (does not duplicate) ADR-0028: G26 is the product requirement that authorizes ADR-0028's line-47 narrowing ("m6 can be narrowed to agent invocations only") once a reliable invocation-source signal exists — the readiness gate + branch protection remain the two independent brakes unchanged; this only narrows the require-APPROVED-for-ALL fallback to require-APPROVED-for-AGENT, never removing the approved-review safety guarantee. The bypass-rate visibility sub-requirement is folded into **G19 by extension** (see above), not a separate metric. MECHANISM (how the coordinator learns the invoker, how out-of-band merges are detected) is deferred to the implementing epic. |
| G27 — Brownfield-adaptive coverage policy | A repo can configure coverage as a **baseline ratchet** (no coverage regression vs the recorded baseline + a configurable new-code coverage target) OR **per-path targets**, instead of only a single repo-wide `test_coverage_percent` hard-fail. **Metric:** on a legacy repo below the global target, **100% of `/code` runs hard-fail on a coverage REGRESSION or an unmet NEW-CODE target while never hard-failing solely because the pre-existing repo-wide percentage is below the global default** — measured per release; with **no coverage-policy config set, behavior is byte-identical to today's single repo-wide hard-fail** (additive/non-breaking, mirrors C-6). Extends **G3** (coverage hard-fail, never silently waived — the ratchet still fails closed) and the **G6** onboarding/portability story. First validated on 1 real legacy-repo run within 1 release of the capability shipping. Traces the Tech-lead + brownfield-onboarding story. MECHANISM (ratchet vs per-path, config key shape, baseline storage) is deferred to the implementing epic. |
| G28 — Org/department-shared context lifecycle | Orgs/departments keep **shared, versioned/pinned context doc sets**; projects consume a pinned version; verifiers surface **drift + provenance** (feature + M3 epic). **Metric:** on a pilot org, **100%** of projects resolve pinned context with provenance and drift within **1 verifier run**, validated within **1 release**. MECHANISM deferred. |
| G29 — Human-readable doc management (first-class) | Every acs producer skill keeps docs human-friendly; each verifier gates readability as blocking findings, mirroring G10 (detail in the feature + C-15). **Metric (new/amended content only; backlog phased via C-15):** **0** unwaived readability findings/release; **0** new lines > 500 chars; new cells ≤ ~50 words. |
| G30 — External-consumer delivery readiness | acs delivers an **external commercial consumer product's** codebase (an agentic hiring SaaS, GMS-internal today with future external sale) end-to-end through the **same gated pipeline** used for this repo's dogfooding — **0 gate escapes** and **100%** of that product's delivery tickets carry the full audit trail (ticket → spec → code → PR → merge) — first validated on **1 real delivery run on that repo within 1 release** of its onboarding kickoff (mirrors how G1/G9/G11 are first validated by an observed live run). Traces the external-consumer-product context in Vision; see **C-16**. |
| G31 — Full behavioral eval coverage for every active plugin (per-skill coverage ratio) | **100% of each active catalog plugin's user-facing skills have a runnable behavioral (artifact-level) eval** — today acs (32 skills), the sole active plugin — measured as `skills-with-a-runnable-behavioral-scenario / total-skills` per plugin, reported per release; the ratio is **monotonically non-decreasing release over release** and reaches **100% within 2 releases** of the delivering capability shipping (N=2). Behavioral = asserts on produced artifacts, never prose (mirrors the harness discipline, `evals/behavioural/README.md`). **Extends G8** (which names only `handoff` as the behavioral gap — the two dashboard skills it also named were removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md)); G31 generalizes the behavioral-coverage obligation to *all* skills of every active plugin and makes the per-plugin ratio the tracked progress number — it does not restate G8's `handoff` clause. Traces the **Tech-lead persona**. |
| G32 — Marketplace-wide eval baseline enforced per plugin (trigger + namespace + release-gate obligation) | **100% of catalog plugins (today 1: acs) satisfy the eval baseline every release**, and the obligation applies to every future catalog plugin on onboarding = (i) a **trigger/routing eval** covering 100% of the plugin's skills, (ii) a **namespace-isolation eval** for any non-acs plugin proving no cross-plugin `.acs/`/`acs:` prefix or token leakage, and (iii) the plugin's **paid eval tier passes as a pre-release gate**, with **0 released versions cut on a failing eval suite** — measured per release. **Extends G20** (which states the baseline as a one-time onboarding checklist) by making it a **recurring per-release obligation** with a measurable pass/fail; cross-references G8/G20 without restating them. Traces the **Tech-lead + Org/Platform-admin personas**. |
| G33 — Full-SDLC phase coverage (every phase has an operating skill + a named accountable role) | **100% of the defined SDLC phases** (define → design → spec → code → PR → merge → release → quality → operate → standards/principles) **have both (a) an operating acs skill and (b) a named accountable role** from the AI-native operating model, with **0 phases reachable only by ad-hoc work** — first validated by an operating-model coverage walkthrough on the dogfood repo within **1 release** of the last committed tail skill (`/acs:create-quality`, `/acs:create-operations`, `/acs:test`, the release-cut capability) shipping. **Deploy is a deliberate exception, recorded as an explicit position:** there is **no deploy skill** — `/acs:setup` installs the CI gates, `/acs:create-operations` documents runbooks, and the release tag triggers the consumer repo's own CD. **Narrowed by the design-phase entry-point fold (ADR 0091):** six of the skills this goal counts (`create-quality`, `create-operations`, `create-principles`, `create-standards`, `create-project`, `standardize-project`) are now internal legs reached through `/acs:create-docs` and `/acs:project`. The measurement is unaffected and the phase coverage does not drop — a leg is still an operating acs skill, with its own gate, delivery ticket and accountable role — but the **command** the coverage walkthrough exercises for those phases is the entry point, not the leg, and the no-deploy-skill position above reads the same way (`/acs:create-docs`' `create-operations` leg documents runbooks). `create-project`, `standardize-project` and `/acs:project` were later removed by [ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md); their phase is ordinary ticket work. **Amended by [ADR 0124](../architecture/adr/0124-remove-create-docs.md):** `/acs:create-docs` was removed, so the quality, operate and standards/principles phases no longer have an operating acs skill — their documents (test strategy and coverage policy; runbooks, release process, observability and incident response; principles and standards) are hand-maintained by the phase's named accountable role, and found where the repo keeps them by the skills that read them (`/acs:create-tech-design`, `/acs:create-impl-plan` and `/acs:review-code` read the standards; `/acs:docs-sync` keeps a touched doc in line with a change; `/acs:run-e2e-tests` still operates the regression side of quality). For those three phases the metric counts (b) the named role plus those readers in place of (a), recorded as an explicit position like the no-deploy-skill one, and no longer counts them as phases reachable only by ad-hoc work. Extends the coverage story of **G8** (skill-quality coverage) without restating it. Traces the AI-native operating model + the full-SDLC coverage feature. |
| G34 — Headless unattended runner (canonical unattended execution mode) | **100% of runner-triggered (unattended) executions run the `complex` delivery path and stop before `/merge-pr`; 0 unattended runs execute a cheap path and 0 unattended runs auto-merge** — first validated by **≥ 1 real runner-triggered `/acs:ship` run** (triggered from a tracker label / chat / CLI) on the dogfood repo within **1 release** of the runner capability shipping (mirrors how G1/G9/G11 are first validated by an observed live run). Extends **G6** (runtime portability) and **G30** (external-consumer delivery readiness). The **normative safety invariant** is stated as **C-18**. MECHANISM (SDK vs CI-runner host, trigger transport, auth) is **deferred to the implementing epic's design phase**. Traces the headless-runner feature + the Codex-rescope note (Features, Out of scope). |
| G35 — Operating-model role accountability (named owner per skill) | **100% of acs operating skills map to exactly one accountable role** in the AI-native operating model (0 orphan skills, 0 skills with no named owner), and the **WIP-cap = human-review-bandwidth rule** is recorded as the governing operating constraint — verified by the operating-model table on the dogfood repo at this amendment's landing release, re-checked each release the skill set changes. ADR 0124's removal of `/acs:create-docs` leaves no orphan: the skill is gone, and the doc sets it delivered are owned by hand by the Principal (principles, standards), the Quality & Evals engineer (test strategy, coverage policy) and the Ops/Release hat (operations runbooks). Traces the AI-native operating model (personas). |
| G36 — Generated-doc validity (readable structure + syntactically valid diagrams, verifier-enforced & consumer-general) | Every acs doc-producing skill (`create-prd`, `create-architecture`, `create-design`, `create-principles`, `create-standards`, `create-quality`, `create-operations`) produces docs that are readable and diagram-valid, enforced by the producing skill's **own verifier** as a delivery-contract gate on **any consumer repo** — not only via this marketplace's own CI. **Sub-metric (a) — diagram validity:** **0** Mermaid syntax errors in diagrams emitted by a diagram-emitting skill (today `create-architecture`, `create-design`) — **100%** of doc PRs from those skills pass a deterministic diagram-lint gate the verifier runs, and **0** doc PRs merge with an invalid/unlinted Mermaid block. **Sub-metric (b) — structure conformance (extends G29, does not restate it):** **100%** of generated docs across all 7 producer skills contain their skill's required sections, in the skill-defined order, with **0** unwaived structure-conformance findings per producer run (G29 keeps the line-length/cell micro-readability metric; G36 adds the macro-structure + diagram-validity dimensions G29's metric does not cover). First validated **within 1 release** of the capability shipping, on the dogfood repo (mirrors how G1/G9/G11 are first validated by an observed live run). Traces the **Solo-developer, Tech-lead, and AI Quality & Evals Engineer** (verifier-efficacy owner) personas; extends **G8** (skill-output quality), **G6**/**C-20** (consumer-general), and **G29** (readability) without restating them. MECHANISM (which lint; whether `mermaid_lint.py` is promoted into the plugin as the shared verifier helper the skill verifiers import; the exact structure-conformance check shape) is **deferred to the implementing epic's design phase** (see **C-21**). |

| G37 — Brownfield requirements extraction (bootstrap the living-requirements doc set from existing code) | A team adopting acs on an existing codebase can **bootstrap the living-requirements doc set by reverse-engineering it from the current code + existing docs** — the requirements-layer analog of create-prd's brownfield PRD mode and create-architecture's brownfield architecture mode — instead of the requirements set only ever accreting incrementally from future `/acs:code` runs. **Measurable success metric:** on a brownfield repo, a single extraction run produces a requirements doc set covering **≥ 90% of the repo's identifiable feature areas** (a feature area = a top-level module / route-group / CLI surface / package the architecture container-component view or a codebase inventory identifies), with **100% of extracted requirements carrying a code-evidence citation** (file/path) and marked **DRAFT / human-confirm-required** (never authoritative without review — **C-22**), **AND 0 feature areas silently omitted** (any area the skill cannot ground is surfaced as an open point, never invented) — first validated on **1 real brownfield repo within 1 release** of the capability shipping (mirrors how G1/G9/G11 are first validated by an observed live run). Extends **G6** (onboarding/portability) and the brownfield-onboarding story; complements create-prd's brownfield PRD mode and create-architecture's brownfield architecture mode without restating them. Traces the **Solo-developer + Tech-lead** (brownfield-onboarding) personas. MECHANISM (exact CLI flags, extraction algorithm, per-file section structure, pipeline sequencing details) is **deferred to the implementing epic's design phase**. |

| G38 — Readable, audience-aware generated docs (extends G29 + G36; adds a blocking audience-style dimension; declutters citations) | Every audience-covered producer skill declares an `audience_style_profile` its **own verifier gates as a blocking finding** — **promoting today's G36 advisory audience-style** — across the extended set = today's **7** audience-style skills (`create-design`, `create-standards`, `create-quality`, `create-prd`, `create-architecture`, `create-operations`, `create-principles`) **plus `code-verifier`'s standalone BLOCKING audience-style dimension 13** over `/code`'s folded plan artifact: **0 unwaived audience-mismatch findings per producer run**, **AND 0 inline code-evidence citations / source clutter in the human-facing body** of `docs/architecture` + `docs/requirements` outputs — citations **relocated** to a machine-facing sidecar/appendix, produced and gated by **`/acs:docs-sync`'s executor/verifier**, so **G37's 100%-code-cited coverage is preserved at 100%** (relocated, never reduced — **C-23**) and G37's metric + **C-22** are **unchanged**. Measured per release on the dogfood repo; first validated within **1 release** of the capability shipping (mirrors how G1/G9/G11 are first validated by a live run). **Extends G29** (line-length/cell micro-readability) and **G36** (structure + diagram validity) without restating them; consumer-general (**G6/C-20**). Traces the **Solo-developer, Tech-lead, and AI Quality & Evals Engineer** personas. MECHANISM (which skills go blocking, the sidecar file shape/name, the exact readability/audience checks) is **deferred to the implementing epic's design phase** (mirrors **C-21**). |

| G39 — Configurable design templates (mirrors `pr_description_template`; extends G6 config-surface + G21 completeness) | **100%** of `/acs:create-tech-design` runs resolve the configured `formats.design_template` (built-in name / `.acs/templates/<name>.md` / absolute path — the **same resolution as `pr_description_template`**), with the template's **required sections enforced as a blocking structure-conformance finding** (defaulted from the template, mirroring **`enforcement.pr_description_sections`**, since retired by ADR 0106); with **no template key set, output is byte-identical to today's built-in default** (additive/non-breaking, mirrors C-6/C-8). Consumer-general (**C-20**): validated by **≥ 1 consumer repo** supplying its own template. First validated within **1 release** of the capability shipping on the dogfood repo (mirrors how G1/G9/G11 are first validated by a live run). Traces the **Tech-lead** + all producer-skill personas. The spec-document companion of this key pair was withdrawn when spec authoring folded into `/code` (**ADR 0066**); the settings schema now declares only `formats.design_template`. MECHANISM (exact schema shape, how the configurable template reconciles with create-design's existing hardcoded `required_sections`) is **deferred to the implementing epic's design phase** (see **C-24**). |

### tabp feature — success metrics *(RETIRED — tabp superseded by an external consumer product; see the MAR-97 Reversal note in Out of scope)*

Historical record only — T1-T7 are frozen (not renumbered, not deleted) and no
longer tracked as live metrics; tabp is retired.

| Metric | Measurable success metric *(historical)* |
|--------|---------------------------|
| T1 — Speed *(retired)* | Screen a 20-CV batch ≥ 70% faster than manual screening, measured within 1 month of the feature's first use. |
| T2 — Reproducibility *(retired)* | ≥ 95% reproducible band/recommendation on a fixed 10-CV regression set, per release. |
| T3 — Evidence & auditability *(retired)* | 100% of judgments cite evidence and produce a scorecard, every run — no recommendation without a traceable rationale. |
| T4 — Fairness *(retired)* | 0 protected/proxy criteria used AND 100% of bias-relevant JD requirements flagged, measured on a ≥ 15-pair test set, per release. |
| T5 — Adoption *(retired)* | ≥ 80% of new TABP role openings use screen-cvs within 3 months of the feature's first use. |
| T6 — Verifier-as-gate *(retired)* | 100% of screen-cvs runs present results only after a clean verifier `pass` verdict from `screen-verifier-subagent.md` (0 results shown on cap-hit at N=3 unresolved-finding remediation attempts), measured per release on the run history in `.tabp/history.json`. |
| T7 — Resumability *(retired)* | 100% of interrupted screen-cvs runs resumable from `.tabp/` persisted state alone (run.json, evidence-*.json, decision.json, history.json), verified by 1 real interrupted-and-resumed run per release. |

## Features (MoSCoW)

The GMS Marketplace currently delivers **one active plugin feature — acs** —
prioritized internally via MoSCoW (tabp is retired; see the stub below). Future
plugins will be added as additional feature sections here, through the **G20**
growth path.

### Feature: acs (Autonomous Coding Skills)

**Must have** *(shipped in v0.1)*
- Claude Code plugin marketplace (this repo) with the `acs` plugin.
- 16 skills: `/setup`, `/ship`, `/handoff`, `/update`, `/install-hooks`, 4
  product-level (`create-prd`, `create-architecture`, `create-project`, `metrics`),
  1 usage dashboard (`usage`), 6 workflow (`create-design`, `create-spec`,
  `create-ticket`, `code`, `create-pr`, `merge-pr`). Verified on disk: `ls
  plugins/acs/skills` = 16. **Historical v0.1 snapshot** — later releases grew
  the skill count past this figure (`/create-quality`, `/create-operations`,
  `/acs:test`; 19 skills as of MAR-114); this bullet records the v0.1
  shipped scope and is intentionally left as-is. The spec-authoring skill listed above was later deleted (**ADR 0066**); `/acs:metrics` and `/acs:usage` were removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md); the current roster is **25** skills, including `/acs:docs-sync`, the six Build/Test skills added by the skills-independence refactor, and one `/acs:create-docs` where ADR 0094 found four doc-set legs that differed only in a table row; [ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md) removed `/acs:project`, its `create-project` and `standardize-project` legs, and `/acs:create-requirements`; [ADR 0124](../architecture/adr/0124-remove-create-docs.md) removed `/acs:create-docs`.
- Hook-checked skill inputs (PreToolUse dispatch, exit-2 blocks, SessionEnd
  safety net). **Amended by the skills-independence refactor:** the hooks no
  longer enforce step ORDER — that is declared in
  `plugins/acs/workflows/ship.yaml` and walked by `/acs:ship` — and each
  pre-hook now checks only the inputs its own skill reads plus a small set of
  safety brakes (lock held, epic, a failed verifier, a missing PR reference).
  Running a skill out of the declared order prints one advisory line and
  proceeds (ADR-0089).
- Workspace partitioned by repo/ticket, outside the consumer repo; locks,
  worktree parallelism. **Historical v0.1 snapshot** — this bullet records
  the v0.1 shipped scope and is intentionally left as-is.
  **Amended by the skills-independence refactor:** the workspace keeps the
  **run ledger** only. A ticket's human-facing documents (`ticket.md`,
  `design.md`, `analysis.md`, `api-contract.md`, `plan.md`, `test-cases.md`)
  live in the consumer repo under `docs/tickets/<ID>/`, committed on the
  ticket branch by `/acs:create-pr` — the only skill that commits (ADR-0127) —
  and reviewed in the PR; the ticket's `status` is derived from
  the ledger rather than stored (ADR-0090). That location is fixed, not a
  setting ([ADR-0102](../architecture/adr/0102-documents-are-found-not-configured.md)).
  **Amended by ADR-0128:** tickets are no longer stored in the docs folder —
  a ticket lives in the workspace and the tracker — and a run's documents
  live one folder per phase: the feature's living analysis under
  `<prd_dir>/features/<feature>/`, the design records under
  `lld/<feature>/<id>/`, and the analysis, plan and test cases of a
  Development run under `docs/development/<feature>/<id>/`; existing
  `docs/tickets/<ID>/` folders are still read
  ([ADR-0128](../architecture/adr/0128-requirements-from-any-container.md)).
  `default_state_root()` now derives the state root,
  `<main-checkout>/.acs/state-machine`, anchored to the main checkout so
  linked worktrees share one state root; no setting overrides it.
- Reflection cycle with a task/result message format and phase artifacts, over subagents named for each skill's own work (ADR 0109). The fourteen authoring skills (brainstorm, create-prd, manage-roadmap, create-ticket, create-architecture, create-tech-design, create-data-design, create-flows, analyze-requirements, create-impl-plan, create-api-contract, create-test-docs, create-e2e-tests, docs-sync) each run a write → judge loop over their own roles — e.g. create-prd's and manage-roadmap's surveyor, author and reviewer (ADR-0145); brainstorm's ideator per lens, author and reviewer (ADR-0152); create-impl-plan's planner and plan-reviewer; analyze-requirements' impact-analyst, analyst and impact-reviewer — with no planning pass before the writer (ADR 0092); `/code` spawns implementers against the plan `/acs:create-impl-plan` approved, and `/acs:review-code` judges the changeset; create-ticket drafts through one author per ticket type and a reviewer, at most two rounds (ADR-0138); the three apply-work skills (breakdown-ticket, create-pr, merge-pr) run **inline** (the coordinator alone, no subagent); the read-only `/acs:audit-design` spawns gap analysts and reports design ↔ code gaps without a write → judge loop (ADR-0122); the read-only `/acs:audit-security` spawns auditors per security category and one refute-by-default adjudicator per candidate finding, and reports only (ADR-0123). 46 agent files exist on disk and only 46 are reachable — every one: 40 agents in the fourteen authoring skills + `/code`'s implementer + `/acs:review-code`'s lens and adjudicator + `/acs:audit-design`'s gap analyst + `/acs:audit-security`'s auditor and adjudicator.
- TDD `/code` with coverage hard-fail and the 16-dimension, multi-lens changeset review loop (≤ 3 iterations).
- Local-first tickets: epics with child fan-out, per-repo id sequence, archive lifecycle.
- Resume at three levels (the step ledger, `/ship`'s walk, mid-skill
  reconcile) + deliberate handoff. **Amended by the skills-independence
  refactor:** `/acs:ship` takes a **ticket id** (ticket creation and design
  are Design-phase work that runs first) and is a thin loop over
  `acs.py workflow next`, which reads the declared `ship.yaml` and reports
  the ready step — or several, run as parallel legs in their own worktrees
  (ADR-0089).
- Requirement clarification ledger; grounding rules; standard completion reports.
- *(Removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md) — acs ships no dashboard and records no usage; tokens, spend and time are Claude Code's to report.)* `acs:metrics` dashboard skill — reads workspace artifacts (`metrics.json`, `tickets-index.json`, per-ticket `pipeline-state.json`, `code-state.json`, `create-pr-state.json`) and renders an interactive HTML dashboard inline in the Claude Code session (`show_widget`) covering: ticket throughput by status/type, pipeline funnel, cost and time per ticket broken down by pipeline step *(the cost half removed by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md))*, test coverage achieved vs target, review iterations before verifier passed, and token burn by role (coordinator/planner/executor/verifier/other). Read-only; no new file writes; no new config; single-repo scope. Traces G5, G7. *(Must have for M2 exit)*
- *(Removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md), with `acs:metrics`.)* `acs:usage` dashboard skill — a separate, shipped delivery-metrics/AI-spend
  split from `acs:metrics`: reads workspace artifacts and renders cost, token,
  and time usage (AI spend) per ticket/run/role/model — including a per-model
  token/cost breakdown, per ticket and repo-level, and each role's
  token-share/cost-share percentage of the ticket's and repo's total, and, per
  run/ticket/skill, the API-duration figure alongside existing wall-clock time
  (mirroring Claude Code's own `/usage` "Total duration (API)" vs "Total
  duration (wall)" split), with graceful "unavailable" degradation when no
  statusLine sample exists — distinct
  from `acs:metrics`'s delivery-KPI focus (throughput, funnel, coverage, review
  iterations). The two
  dashboards partition **delivery KPIs** (`acs:metrics`) from **AI-spend
  tracking** (`acs:usage`). Read-only; no new file writes; no new config;
  single-repo scope. Verified on disk: `plugins/acs/skills/usage/SKILL.md`.
  Traces G5, G7. *(Its cost, cost-share and API-duration figures were removed
  by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md): `acs:usage` reports tokens and wall-clock time only, and there is no
  statusLine sample left to degrade from.)*
- **Scope-argument note (MAR-1, ADR 0082).** Both bullets above promise, quoted
  in full: *"Read-only; no new file writes; no new config; single-repo
  scope."* MAR-1 introduced exactly two new persisted files — a
  session-correlation marker and a cost-samples log (plus a cost-allocation
  cursor) — without amending or weakening either clause: the clause's
  subject is these two **dashboard skills** themselves, and both remain
  strictly read-only, gaining no write of their own. The two new writes are
  performed by the **hook layer** (`pre-<skill>.py`/`acs_lib.run_pre` for
  the session marker; the opt-in `statusline.py` for the cost-samples log
  and cursor) — a different component, already a writer of per-checkout
  state into the same `sessions/` directory before this ticket. `single-repo
  scope` and `no new config` are unaffected: nothing is written into the
  consumer repo, and no `settings.json` key is introduced. *(The cost-samples
  log, its cursor and `statusline.py` were removed by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md), and the session
  marker by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md) together with both dashboard skills, so this note
  is moot.)*
- Convention enforcement as a required merge gate — `/acs:setup` Step 3 (`setup_wizard.py apply`) scaffolds a repo-side CI check (`.github/workflows/acs-conventions.yml`) backed by a stdlib-only `.acs/ci/check-conventions.py` (fail-closed on malformed conventions, checking a repo with no settings file against the defaults; modes `pr` / `pre-push` / `commit-msg`) compiled from the configured `formats.*`, plus an `enforcement` settings block (`checks.{branch_name,pr_title,pr_description,acs_label,commit_message}`, `require_label`, `exempt_label` default `acs-exempt`, `exempt_branches`, `pr_description_sections`). Wired as a required status check on the consumer repo, it blocks non-exempt branch/title/description/label/commit-message violations even on PRs that bypassed `/acs:create-pr`; the `acs-exempt` label and a release-branch allowlist are the escape hatch. **Narrowed (MAR-592, ADR 0106):** in CI it now blocks only a PR whose description names no ticket (the acs id, `#<n>` or an issue link); `checks.pr_title`, `checks.pr_description`, `checks.acs_label` and `pr_description_sections` are retired (accepted and ignored), and `checks.branch_name` / `checks.commit_message` gate only the local `pre-push` / `commit-msg` hooks. Observed live on this repo (ruleset 17602044, `active` on `main`; "Branch / PR / commit conventions" is a required context). Traces G9 (+ the Tech-lead persona). **MAR-9 (PR #50, pending merge)** extends this: the exempt PRs the gate lets through then land via a sanctioned merge path — `/acs:merge-pr --pr <n>` (also `#n` / a PR URL) runs the same four readiness dimensions and branch/worktree cleanup as the ticket path but resolves no ticket, writes nothing to the workspace, and skips tracker sync and archiving (it once bumped a repo `pr_merged` metric, removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md)), refusing and redirecting when the PR is actually ticket-backed; and `/acs:setup` (opt-in, default-on) wrote an idempotent, marker-delimited `CLAUDE.md` acs-managed block (rendered from `templates/CLAUDE.acs.md`) that steered in-repo Claude sessions to ship via `/acs:ship` instead of a raw `gh pr create`, making the pipeline the default rather than only the gate — **removed (MAR-592): setup no longer writes into `CLAUDE.md`, and the template is gone**. **Maturing:** in addition to today's `--label ACS`, conditional `--milestone`, and `Closes #` body line, `/acs:create-pr` also sets the PR **assignee** (plus reviewers/labels beyond `ACS`/Project membership per the Two-way tracker sync feature's Group A) — see the Two-way tracker sync Should-have above and **G22**.
- `/acs:install-hooks` skill — the `pre-commit install` equivalent for acs (per-clone, user-invoked): installs the config-driven local git hooks (`commit-msg` + `pre-push`) that run the same `check-conventions.py` before a commit or push leaves the machine. A committed `.acs/ci/install-hooks.sh` lets teammates run it without the plugin. Traces G9 (+ the Tech-lead persona).
- **Tracker-first delivery (PRD-optional mode)** — a **configurable governance mode**
  so a team with no PRD/roadmap/architecture can deliver requirements that live only
  in a remote tracker (GitHub Projects) through the **same gated pipeline**.
  When upstream product docs are **absent**, the imported tracker issue (description +
  acceptance criteria) is the **requirement source of truth**; the conformance chain
  **degrades gracefully** — a missing upstream artifact makes only its own trace step
  **N/A**, never a hard block — while TDD, coverage hard-fail, the 15-dimension review,
  audit trail, and merge readiness are **unchanged**. Builds on the existing
  `/acs:create-ticket <remote-key>` import + two-way tracker sync (Should-have, above;
  `gh`). **Divergence (C-3):** with **no PRD present**, tracing is N/A and the
  tracker ticket governs (nothing to flag); with a **PRD present**, today's behavior
  is kept — trace, flag divergence, user decides. This is **graceful degradation of
  the existing pipeline, not a parallel workflow**, and acs **never auto-authors a PRD
  without opt-in** (see Constraints). Traces **G11** (+ the Team-with-a-tracker-only-PO
  persona). *(Must have — urgent; see roadmap E6.)* The mechanism (config key name,
  explicit opt-in vs auto-detect, design-step optionality) is **deferred to the
  tracker-first epic's design phase** — this PRD states the requirement (what).
- **Complexity-adaptive delivery** *(shipped — MAR-55 epic: MAR-56/57/58/59/60/61
  merged to main; re-founded on delivery paths by ADR-0095)* — acs scales the
  amount of process/structure it applies to a ticket based on the ticket's
  **complexity** AND the level of **human supervision**, instead of running the
  full plan-execute-verify ladder on every ticket. **Framing principle
  (autonomous-first):** acs is autonomous-first — the in-loop quality gate on
  every path is the **verifier subagent**, and the human-in-the-loop checkpoint
  is the **PR review** before merge, not an inline human-approval gate. What
  scales with complexity is the *amount of process* (iteration ceiling and the
  review's shape), **not whether the verifier runs**: the verifier always runs,
  and the TDD/coverage gate always runs, on every path. (This generalizes
  Claude Code's own adaptivity — Plan mode for complex, skipped for simple —
  but keeps an automated in-loop gate because acs must stay correct on
  unattended `/acs:ship` runs where no human is watching.) Spec content is
  authored inside `/acs:create-impl-plan`'s plan when `<partition>/specs/` is
  absent or empty, and pre-existing specs are read unchanged when they are
  present — a fold that was "universal across every lane" (MAR-59, ADR 0066)
  and is now simply unconditional, there being no lane to be universal across.

  **Routing is ONE judgement, made once, from the implementation plan.** After
  `/acs:create-impl-plan` publishes `plan.md`, `/acs:ship` judges the ticket
  onto one of four **delivery paths** and records it, with the sentence that
  decided it, on `pipeline-state.json`. Four paths, cheapest first:

  1. **`trivial`** — one executor, one verifier pass that may iterate at most
     **once** on blocking findings (2 execute→verify rounds, ADR-0034 as
     amended 2026-09-14). Skips `create-test-docs` and both e2e steps. The
     verifier still gates; there is no human-approval gate.
  2. **`small`** — one executor, the same 2-round ceiling, and the full step
     set: test docs and e2e when configured.
  3. **`standard`** — up to **3** execute→verify rounds against the plan
     (never a per-iteration re-plan), a single-subagent review over all 16
     dimensions — **Regression-risk (git-history)** is the one a cheap path
     skips, and `standard` is deep enough to owe it —
     a deterministic plan-approval record (`states.plan_approved`, computed
     from the plan's own content by a hook script and gating nothing this
     release), and the `full_verify_stop` boundary that ends `/acs:ship`'s run
     rather than carrying the review's context onward.
  4. **`complex`** — `standard` plus parallel executors, and the 16-dimension, multi-lens review:
     4 parallel lenses, each reading a distinct evidence source, with a
     coordinator-performed adversarial merge pass before findings count.

  Apply-work skills (create-pr, merge-pr, and breakdown-ticket — create-ticket
  until ADR-0138 gave its draft a type author and a reviewer) run **inline**
  (the coordinator alone, no subagent), never a reflection loop, on every path.

  **How this differs from what shipped in v0.3.0, and why.** The MAR-55 model
  routed on **two axes — `size` × `stakes`** — captured at `/acs:create-ticket`
  and assembled into four lanes by `derive_lane`, with a `stakes = high` floor,
  an upward-only mid-flight escalation that raised the lane on the first
  higher-stakes signal, and a user-confirmed de-escalation as the only way
  down. Every one of those parts existed because the classification was made
  before anyone had read the code, and therefore had to be revisable. Judging
  from the plan removes the premise: the plan's file map, test strategy and
  named surfaces are the evidence the axes were guessing at, so the judgement
  is made once and never moves. The high-stakes floor survives as judgement
  rather than a glob — a change to auth, payments, a migration, a stored shape
  or a public API is `standard` or `complex` however small it is, which the
  rubric in `skills/code/references/classify.md` states outright and the
  verifier's `path audit` dimension enforces. Rigor is never silently dropped.
  Traces **G14, G15, G16, G25**.
- **Full-SDLC coverage (framing note, not a new skill)** — every SDLC phase
  has both an operating acs skill and a named accountable role (see the
  AI-native operating model, above Goals): release (**G17**, roadmap Wave 3),
  create-quality + `/acs:test` (**G8**, roadmap Wave 1 LEAD), create-operations
  (**G19**, roadmap Wave 1/4), standards/principles (**G10**, roadmap Wave 2).
  Records the deliberate **no-deploy-skill position**: `/acs:setup`
  installs the CI gates, `/acs:create-operations` documents runbooks, and the
  release tag triggers the consumer repo's own CD — acs never ships a deploy
  skill. The existing **`/acs:help`** discoverability feature (Could-have,
  below) gains importance for the operating model's non-builder roles (PdM,
  Principal, Quality) as an existing feature, cross-referenced here, not
  re-scoped. Traces **G33**. *(Amended by
  [ADR 0124](../architecture/adr/0124-remove-create-docs.md): no skill
  operates the quality, operate or standards/principles phases any more —
  their documents are hand-maintained by the named role and found by the
  skills that read them; `/acs:run-e2e-tests` and `/acs:release` still
  operate the regression and release sides.)*

**Should have** *(shipped in v0.1, maturing)*
- Two-way tracker sync (GitHub Projects via `gh`), remote import.
  **Maturing (complete, lifecycle-accurate field coverage):** extends today's sync —
  create-ticket already fills Type/Status(in-progress)/Labels/Assignee/Milestone and
  merge-pr already sets Status→Done — with two grouped field sets. **Group A — PR
  metadata acs sets on create/update:** assignee (always the PR author — the
  authenticated `gh` user running the pipeline), reviewers, labels beyond `ACS` (e.g.
  the type label, mirroring the issue), and Project membership + field values for the
  PR itself, in addition to the existing `Closes #<issue>` link and milestone. **Group
  B — ticket fields acs keeps in sync with the tracker across the pipeline lifecycle:**
  Status at every stage (including the new **in-review** transition when
  `/acs:create-pr` opens the PR, alongside the existing in-progress-at-create and
  done-at-merge transitions), assignee, priority, story points, parent/epic link (as an
  explicit named Project field), and Project field values. MECHANISM (reviewer source,
  which Project Status option maps to each stage, the priority/story-points/parent
  field-to-column mapping) is deferred to the implementing epic's design/spec phase,
  matching every other deferral in this PRD. Traces **G22**.
- **Configured e2e test layer with an optional enforceable merge gate** — the opt-in `tests.e2e` layer ships today (`command` + optional `setup`/`teardown`; unset = no e2e suite): `/acs:code`'s folded plan-phase Test plan declares e2e impact, `/acs:code` authors/runs affected e2e tests in the same changeset, and the code-verifier runs the FULL suite (no green run, no zero-findings verdict). **New:** `/acs:setup` can scaffold a repo-side e2e CI workflow + runner and wire it as a REQUIRED status check on the consumer repo (opt-in, fail-closed), so a red e2e blocks PR merge — symmetric to the G9 convention gate and the G3 coverage hard-fail, and making the today-report-only `/acs:merge-pr` CI read ENFORCEABLE via branch protection. A fresh `/acs:setup` **explicitly offers** e2e configuration (candidate-detected), rather than leaving it in the silently-defaultable optional batch — the exact prompt mechanism is deferred to the implementing ticket's design/spec phase. **Superseded (MAR-592):** setup no longer configures an e2e suite — `tests.e2e` is set by hand — and offers the e2e gate only once one is configured. Traces G13, G9, **G21**. *(The opt-in invariant is preserved: no `tests.e2e`, no e2e suite and no gate.)*
- `docs_only` fast-path; PR-size control with ticket splitting.
- Per-role model + effort configuration *(shipped in v0.1, maturing)* — users can pin a specific model version (e.g. `claude-sonnet-5` / `claude-opus-5`) and set a reasoning effort per role in `.acs/settings.json` for the roles `executor` and `verifier` (a `planner` entry is still accepted but inert since ADR 0092) — plus per-skill overrides (`models.overrides.<skill>.<role>`); a role value is a bare model string or a `{model, effort}` object, resolved override → role → inherit. A fresh `/acs:setup` actively offers every user-configurable acs setting, so no user-settable capability is reachable only by hand-editing `.acs/settings.json`; the three under-offered surfaces today are per-role model at specific-version granularity, per-role effort, and e2e (traces **G21**). **Superseded (MAR-592):** `/acs:setup` no longer offers models or effort — they are set by hand in `.acs/settings.json` — so enhancement (1) below no longer applies to setup. **Maturing enhancements (committed):** (1) init discoverability — a fresh `/acs:setup` actively PROMPTS for per-role model at SPECIFIC-VERSION granularity (offering version-pinned choices, e.g. `claude-opus-5` / `claude-sonnet-5`, not only coarse tiers) AND for per-role reasoning EFFORT as a first-class choice (not only a documented example), so the choice is fully discoverable — the exact init UX is mechanism, deferred to the implementing ticket's design/spec phase; (2) up-front value validation — validate supported effort values and model ids fail-closed at config time with a helpful error, instead of failing late at subagent-spawn time (effort values are validated fail-closed by the runtime gate as of MAR-516; model-id validation is still absent) — the supported-model-id/effort source-of-truth is mechanism, deferred to the implementing ticket's design/spec phase. Traces G7 (observability/config surface — see the "convenience config (…models…)" framing below), **G21**. See roadmap **v0.3.4** (init prompt) and M3 Wave 4/v0.4.6+ (up-front validation + docs) for the committed delivery items.
- *(Removed by [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md) — acs no longer ships a status line; `statusLine` is the user's own Claude Code setting.)* Status lines layer acs state onto Claude Code's defaults, never replacing them — both the prompt line and the reflection agent-panel compose with Claude Code's default rendering and add acs context on top: the **prompt** line surfaces the default's standard context (model, cwd, git branch, context-left, output style) **plus** acs pipeline state (active ticket, step glyphs, cost, lock); the **agent panel** keeps every non-acs row at its Claude Code default and enriches the recognized reflection-subagent rows with acs state (phase, role, ticket, tokens, elapsed), with room to surface more acs-relevant fields. *(Traces G7.)*
- Behavioral eval harness for skills: free contract/gate smoke (pre-commit + CI) + paid agentic evals as a pre-release gate. *(Delivered in M2, Epic E1. Traces G8.)*
- **Full behavioral eval coverage + per-release eval baseline** — extends the shipped eval harness (E1) with behavioral (artifact-level) scenarios for the currently-uncovered acs skills (the product-producer skills `create-prd`, `create-architecture`, `create-tech-design`, plus `create-pr`, `merge-pr`, `ship`, `handoff`) and a per-plugin coverage-ratio report, and wires the trigger + namespace-isolation baseline as a recurring per-release gate (not only a one-time onboarding check). Eval coverage is **additive over the shipped harness** — behavioral/LLM evals stay local-only, never in CI (C-17); the manual pre-release paid gate is acs-evals' paid tier (G32(iii)). MECHANISM (which scenarios, scripted vs documented baseline check, where the coverage ratio is reported) is **deferred to the implementing epic's design/spec phase**, mirroring every other deferral in this PRD. Traces **G31, G32** (extends G8/G20).
- **First-class release versions + one-command release cut** — acs's release process gains two related capabilities: (a) a **cut-release capability** that aggregates the merged tickets belonging to a version into changelog/release notes, bumps the version, tags the commit, and creates the GitHub release — filling today's manual "release: cut vX.Y.Z" gap (see README "Releasing & updating"); and (b) the create-prd **roadmap models release versions as first-class planning units** distinct from milestones, with an explicit version → milestones/epics mapping (today the roadmap only *labels* milestones with versions, e.g. "M3 — v0.4.0"). This likely warrants a new producer/apply-work skill (e.g. `/acs:release` or `/acs:create-release`), but the exact **skill name/shape, the version-object schema, and the release-cut implementation are MECHANISM — deferred to the implementing epic's design phase** (mirrors the Notion/multi-runtime/org-policy deferrals above). Traces **G17**. See roadmap M3 Wave 3 (v0.4.2) for the committed delivery item.
- **Guided architecture selection — curated catalog, select-not-author** — `/acs:create-architecture` gains a **curated acs-shipped catalog** of common tech stacks, NFR templates, and architecture/design patterns, **pre-filtered/ranked** by what the PRD + codebase imply, so the user **selects/refines** from the most relevant options across all FOUR categories (techstack, NFRs, architecture patterns, design patterns) instead of inputting from scratch. This **enhances the existing `/acs:create-architecture` skill and adds no new doc set**. The **catalog source-of-truth and the exact selection UX are MECHANISM — deferred to the implementing epic's design phase.** Traces **G18** (+ the Tech-lead persona). See roadmap M3 Wave 4 (v0.4.6+) for the committed delivery item.
- **Failure-mode / pipeline-health observability** — a failure-signal view:
  verifier cap-hits, gate-block counts, coverage hard-fail incidents, stale locks,
  and abandoned/handed-off tickets — read from existing workspace artifacts
  (read-only, no new config). It was to extend the dashboard surfaces
  (`acs:metrics`, `acs:usage`); those were removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md), so the
  mechanism — including whether acs renders anything at all — is open, deferred to
  the implementing ticket's design/spec phase. Traces **G19**. See roadmap M3 Wave 4
  (v0.4.6+) for the committed delivery item.
- **Workflow-gap promotions (four items, AI-native operating model follow-through)**:
  1. **Team-shared delivery state (G23/G24) promoted to a P0 prerequisite for
     multi-person teams**, with **tracker-first (G11) recorded as the
     sanctioned INTERIM team protocol** until G23/G24 ship (residual risks:
     cross-machine id collisions in branch names; lock visibility gaps across
     engineers). Extends the existing G23/G24 features (above) without
     restating them. Traces **G23, G24, G11**.
  2. **Team-mode init option** — a `/acs:setup` option that scaffolds
     **CODEOWNERS** mirroring the repo's own load-bearing paths (auth,
     payments, migrations, public API) plus docs-path ownership. It named
     `settings.high_stakes_paths` until ADR-0095 retired that list with the
     stakes axis it fed; the paths themselves are still the right input, and
     this option's design phase settles where it reads them from.
     **Role gates live at the forge, not in acs** (the **C-19** discipline) —
     acs scaffolds the CODEOWNERS file; GitHub enforces it. **MECHANISM**
     (exact CODEOWNERS template, path-to-owner mapping) is **deferred to the
     implementing epic's design phase**. Traces **G12, G24** + the AI-native
     operating model.
  3. **Design sign-off surface** — for a change the user designs with
     `/acs:create-tech-design` (no ticket flag since ADR 0139), publish the
     approved `design.md` to a **shared reviewable surface** (a tracker issue
     or a docs PR) for **Principal AI Platform sign-off** — today `design.md`
     is machine-local, the one real role-separation break in the pipeline.
     *(Partly delivered by [ADR 0135](../architecture/adr/0135-create-tech-design.md):
     the design is now `tech-design.md`, versioned in the Design folder, and the
     sign-off is recorded in it with `/acs:set-doc-status approved`.)*
     **MECHANISM** (which surface, transport) is **deferred to the
     implementing epic's design phase**. Traces the AI-native operating model
     + **G10**.
  4. **Planner user-confirmed stakes-bump** *(RETIRED — the standalone planner
     subagent this item described was deleted along with spec authoring,
     folded into `/code`'s plan phase; see **ADR 0066**)* — this mechanism no
     longer applies. **G25** covered a stakes correction discovered during
     implementation by escalating in flight; since ADR-0095 it covers the same
     ground earlier and better — the rigor judgement is made from the plan
     itself, so a load-bearing surface the request never mentioned is visible
     before any code is written. No replacement is needed.
- **Headless unattended runner** — a canonical **unattended execution mode**,
  mechanically an **autonomous `/acs:ship`** (Agent SDK / CI runner),
  triggerable from a **tracker label / chat / CLI**. Governed by the **C-18
  safety invariant**: unattended execution **always** runs the
  **`complex` delivery path** — no configuration and no plan-based judgement
  can put an unattended run on a cheap path — and **always stops before
  `/merge-pr`**.
  Traces **G34** (extends G6, G30). **MECHANISM** (trigger wiring, Agent-SDK
  vs CI-runner host, auth) is **deferred to the implementing epic's design
  phase**. *Consequence:* the v0.5.0 multi-runtime (Codex) epic (roadmap M4)
  **re-scopes in intent** from a full-pipeline port to **triggering the runner
  + light authoring skills**, consistent with the already-documented Codex
  constraints (no skill-invocation hook matcher, no `SessionEnd` event,
  `PreToolUse` a guardrail rather than a complete enforcement boundary — see
  the Multi-runtime Could-have below and Reversal note MAR-2).
- **Readable, audience-aware generated docs (citation-decluttered)** — extends
  the Could-have doc-quality features below (**G29** readability-gate, **G36**
  validity-gate) by making audience-awareness a **blocking** verifier finding
  rather than advisory, and by decluttering evidence from the human-facing doc
  body — three threads, without restating G29/G36: (i) **promote** today's
  advisory `audience_style_profile` (already shipped on `create-design` and the
  8 audience-style skills under G36) to a **blocking** delivery-contract gate,
  landing as `code-verifier`'s standalone **blocking audience-style dimension
  13**, judging `/code`'s folded plan artifact; (ii) **relocate** code-evidence citations/sources out of the
  human-facing `docs/architecture` + `docs/requirements` bodies into a
  machine-facing sidecar/appendix so the body reads cleanly, produced and
  gated by **`/acs:docs-sync`'s doc-updater and drift-reviewer** for a ticket's changeset —
  **G37's 100%-code-cited contract and C-22 are preserved, citations relocated
  not deleted (C-23)**. Traces **G38**. Pairs with new constraint **C-23**.
  MECHANISM (which skills go blocking, the sidecar shape/name, the exact
  audience/readability checks) is **deferred to the implementing epic's design
  phase** (mirrors C-21). See roadmap **M3 Wave 4 — shipped v0.4.5**.
- **Configurable design templates (`formats.design_template`)** —
  `/acs:create-tech-design` resolves a configured document template exactly the way
  `/acs:create-pr` already resolves **`formats.pr_description_template`**
  (built-in name / `.acs/templates/<name>.md` / absolute path), with the
  template's required sections enforced as a **blocking structure-conformance
  finding** defaulted from the template — mirroring
  **`enforcement.pr_description_sections`** (since retired by ADR 0106).
  Consumer-general (**C-20**): any
  consumer repo supplies its own design template. Additive/non-breaking: with
  **no template key set, output is byte-identical to today's built-in
  default**. The spec-document companion of this key pair was withdrawn when
  spec authoring folded into `/code` (**ADR 0066**). Traces **G39** (extends
  the G6 config surface + G21 completeness). Pairs with new constraint
  **C-24**. MECHANISM (the exact `formats` schema shape — `formats` is
  `additionalProperties:false`, so the keys must be declared — and how the
  configurable template reconciles with the skill's existing hardcoded
  `required_sections`) is **deferred to the implementing epic's design
  phase**. See roadmap **M3 Wave 4 — shipped v0.4.5**.

**Could have**
- Scheduled background tracker sync; cross-machine handoff (shared workspace) — both sequenced into v0.7.0 (see roadmap M6); additional description templates. *(2026-10-05: cross-machine handoff of one ticket between members ships as `/acs:handoff` over a hidden git ref, [ADR-0131](../architecture/adr/0131-ticket-handoff-between-members.md); a shared workspace remains open.)*
- **Team-shared delivery state (shared/central workspace + collision-free ids)** — a
  configurable **shared workspace** (or a shared allocation authority / tracker-issued
  identity) so a team on one repo shares tickets/ids/locks/index with **0
  cross-engineer id collisions** and cross-engineer lock visibility. **Builds on** the
  "cross-machine handoff (shared workspace)" Could-have above (roadmap M6) — this
  generalizes it from *handoff* (one engineer, different machines) to *concurrent team
  delivery* (multiple engineers, same repo, at once). Traces **G23** + the
  Team-on-a-shared-repo persona. **MECHANISM** (shared-mount vs synced workspace vs
  tracker-as-id-authority vs a shared counter service; how locks federate) is **deferred
  to the implementing epic's design phase.**
- *(Retired by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md) — acs records no usage and ships no dashboard to
  roll up.)* **Department metrics rollups** — project → department → org rollups of delivery
  throughput / cost metrics (token and time figures — acs records no dollar figure
  since [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md)), extending the `acs:metrics` / `acs:usage` dashboard surface
  (read-only, same no-new-config discipline as G7). Traces the **Org/Platform-admin
  persona** and the hierarchy goals (**G24**; relates to **G19** observability).
  MECHANISM (rollup source, org/dept grouping key) deferred to the implementing
  ticket's design/spec phase.
- **Discoverability — skill index / next-step advisor** — with 32 acs skills
  (2 tabp skills retired) there is no in-plugin "what can I do / where am I in
  the pipeline / what's the next step" surface today; `install-hooks` and `update` are
  `disable-model-invocation: true` (verified in frontmatter) so they are
  discoverable only if the user already knows them. Adds a read-only skill index /
  next-step advisor (e.g. `/acs:help`) that lists available skills and the current
  ticket's next pipeline step from workspace state. Mechanism deferred to the
  implementing ticket's design/spec phase. Distinct from the M3 onboarding-polish
  epic (which addresses `/acs:setup` flows, not a skill catalog); maps to the
  Solo-developer persona. See roadmap M3 Wave 4 (v0.4.6+) onboarding-polish epic.
- **Invoker-scoped merge governance + out-of-band reconciliation** — scope
  ADR-0028's approved-review mandate (m6) by invoker: agent-invoked merges keep
  the APPROVED requirement; human-invoked merges defer to the repo's own branch
  protection. Detect an out-of-band-merged PR whose ticket is still `in_review`
  and reconcile state (ticket→done, archive partition) rather
  than leaving it stranded; surface bypass-rate as a failure signal (via G19).
  This **preserves ADR-0028's core safety guarantee** — a merge still happens
  only when the readiness gate + branch protection pass — and only narrows the
  require-APPROVED-for-ALL fallback to require-APPROVED-for-AGENT, exactly the
  narrowing ADR-0028 line 47 anticipates. **MECHANISM** (a reliable
  invocation-source signal, out-of-band detection, reconciliation transport) is
  **deferred to the implementing epic**. Traces **G26** + the Solo-developer /
  Tech-lead personas. See roadmap M3 Wave 4 (v0.4.6+).
- **Brownfield-adaptive coverage policy** — a configurable coverage policy:
  **baseline ratchet** (no regression + a new-code coverage target) or
  **per-path targets**, instead of only the single repo-wide hard-fail;
  additive (unset config = today's single hard-fail). **MECHANISM** (ratchet vs
  per-path, config key shape, baseline storage) is **deferred to the
  implementing epic**. Natural companion to brownfield onboarding — a
  coverage baseline pairs naturally with brownfield readiness setup. Traces **G27**
  (extends G3, G6) + the brownfield-onboarding story. See roadmap M3 Wave 4 (v0.4.6+).
- acs maintains the `quality/` and `operations/` doc sets for consumers (test strategy + release/ops runbooks) via `/acs:create-quality` and `/acs:create-operations`, plus `/acs:test` — a schedulable regression runner that triages failures and opens a ticket per regression (closed loop). *(Proposed — see [ADR 0011](../architecture/adr/0011-sdlc-doc-sets-quality-and-operations.md).)*
- **acs maintains the `principles/` and `standards/` doc sets for consumers** — engineering principles (e.g. `/acs:create-principles` → `principles/`) and coding standards/conventions (e.g. `/acs:create-standards` → `standards/`), each a product-level producer skill with its own executor/verifier pair and acs-shipped templates, following the one-skill-per-set pattern of `/acs:create-architecture` and the proposed `/acs:create-quality` / `/acs:create-operations` (see [ADR 0011](../architecture/adr/0011-sdlc-doc-sets-quality-and-operations.md)). These sets sit between architecture and design in the conformance chain: **PRD → architecture → standards → design → code**, each level verified against the one above it. Design and code MUST conform to the standards docs; the `/code` `code-verifier`'s technical-standards dimension and the design verifiers check conformance and block violations (no silent waivers). Traces G10 (+ the Tech-lead persona). *(Proposed — extends the chain at workflow.md and docs/README; see Constraints.)*
- **Architecture doc set gains an explicit project-structure target** — the `/acs:create-architecture` output set adds a project-structure document (the intended repo layout, derived from the C4 container/component views) as the canonical target a repo is expected to match — the layout a repo's structure is reviewed against. Traces G10.
- **`/acs:standardize-project` — brownfield standardization (separate from `/acs:create-project`, which stays greenfield-only)** *(removed — [ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md) retired both project skills: setting up a repo is ordinary ticket work, the CI gates come from `/acs:setup`, and the principles and standards from `/acs:create-docs` — since removed in turn by [ADR 0124](../architecture/adr/0124-remove-create-docs.md), leaving them hand-written)* — audits an EXISTING repo against its principles + standards doc sets, the architecture project-structure target, and acs-readiness tooling (coverage/CI/pre-commit/e2e harness — scaffolding a repo-side e2e CI workflow + runner for an EXISTING repo that lacks one, the brownfield counterpart to greenfield-only `/acs:create-project`'s scaffold; wiring the resulting check into branch protection stays `/acs:setup`'s job (Decision D1) — standardize-project never mutates branch protection), then **additively** sets up the missing docs/config/tooling as **one reviewed PR**. It NEVER moves or renames existing source; structural gaps versus the target layout become **recommended follow-up tickets**, not in-place moves. Traces G10, G13 (+ the Tech-lead persona). *(Proposed; additive-only — see the C-2 guardrail in Constraints & assumptions.)*
- **Amendment to the six bullets above — the design-phase entry-point fold
  (ADR 0091).** The four doc-set producer skills and the two project-scaffold
  skills all shipped as proposed, and each keeps everything those bullets
  promise it: its own subagents, its acs-shipped
  templates, its gate, its delivery ticket and its own docs-only PR. What
  changed afterwards is only the **surface**: they became internal legs, and
  the only user-facing commands for them became `/acs:create-docs <set|all>`
  (quality, operations, principles, standards) and `/acs:project` (which picks
  `bootstrap` or `standardize` from declared on-disk evidence, so the
  greenfield/brownfield split those bullets draw is now a mode the umbrella
  detects rather than two commands a user chooses between). Read every
  `/acs:create-quality`-style command spelling in the bullets above as the
  skill it names, not as a command a user types. The one-skill-per-set pattern
  and the conformance chain are untouched. ([ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md) later removed
  `/acs:project` and both project-scaffold legs, and
  [ADR 0124](../architecture/adr/0124-remove-create-docs.md) removed
  `/acs:create-docs`: the four doc sets are hand-written now, and the
  conformance chain reads them where they are.)
- **Human-readable doc management (readability verifier-gate)** — every acs producer
  skill's verifier enforces doc readability as blocking findings: progressive
  disclosure, evidence archived to appendices, TOC on long docs, no mega table cells.
  Mirrors the G10 standards-conformance verifier-gate. Traces **G29**. MECHANISM (the
  per-producer readability checks, appendix/history layout) deferred to the
  implementing epic's design phase. Pairs with new constraint **C-15**.
- **Generated-doc validity gate (diagram-lint + structure-conformance, verifier-enforced,
  consumer-general)** — every acs doc-producing skill's verifier (`create-prd`,
  `create-architecture`, `create-tech-design`, and — until ADR 0124 removed it —
  `create-docs` for the four doc sets) gains (i) a **real Mermaid
  diagram-lint gate** — promoting today's soft "diagrams present … and syntactically
  plausible" prose check (`create-design/SKILL.md`) into a blocking lint finding — for any
  skill that emits diagrams (today `create-architecture` + `create-tech-design`; stated
  generally so a future diagram-emitting doc is auto-covered), and (ii) a
  **required-section / structure-conformance** check, enforced as blocking findings,
  mirroring the G10 standards-conformance and G29 readability verifier-gates. Applies on
  the **consumer repo** (settings-driven, **C-20**), not only via this marketplace's own
  CI. MECHANISM (which lint; whether `mermaid_lint.py` — today a marketplace-only,
  deterministic, no-Node pre-commit/CI check — is promoted into the plugin as the shared
  stdlib helper the verifiers import; the exact structure-conformance check shape) is
  **deferred to the implementing epic's design phase**. Traces **G36**. Pairs with new
  constraint **C-21**.
- **Configurable doc-set storage location (external/local paths)** *(superseded — [ADR-0102](../architecture/adr/0102-documents-are-found-not-configured.md) removed the per-set path keys this feature would have generalized: documents are found through `CLAUDE.md` and the repo, not configured)* — each acs doc set's path is independently configurable and may point to an absolute/external path outside the consumer repo (not only repo-relative); generalizes the per-set path keys under one doc-set storage-location config surface; producer skills resolve the configured location and preserve a reviewable diff there. This is the committed near-term deliverable. Traces extended G6.
- **Pluggable remote docs backend (Notion)** — mirrors the existing `tracker.provider` precedent (`local` filesystem default + `notion` as the first remote provider); supports BOTH modes per backend: (1) **publish/mirror** — repo stays source of truth, the docs-only PR is preserved, content synced to Notion for reading; (2) **authoritative-remote** — Notion is the system of record, no repo copy, review/audit happens in Notion. The **MECHANISM** — Notion API/auth, markdown→Notion-blocks mapping, PR-less vs sync delivery, per-mode review/audit — is **deferred to a dedicated future Notion/remote-docs epic's design phase**, mirroring how this PRD defers tabp's mechanism. Auth via external CLI/integration; no secrets in settings (mirrors the `tracker.provider` precedent and the Safety NFR). Traces extended G6. **Tentative version home: v0.6.0** (see roadmap M5 — v0.6.0), sequenced after the v0.4.x waves; the MECHANISM deferral above is unchanged.
- **Opt-in reverse-bootstrap from tracker + codebase** — an **opt-in** growth path
  that seeds a baseline `prd.md`/architecture by reverse-engineering from imported
  tracker issues plus the existing codebase, giving a tracker-only team a starting
  product-doc set **only when they ask for it**. Never automatic; tracker-first
  delivery works **without** it. Traces **G11**. *(Proposed; opt-in only — see the
  C-5 guardrail in Constraints & assumptions.)*
- **`/acs:create-requirements` — brownfield requirements extraction (reverse-engineer
  the living-requirements doc set from an existing codebase)** *(removed —
  [ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md): a repo's requirements set, when present, stays optional
  context its readers use, but acs no longer produces it)* — a new producer skill
  in the `create-*` family (alongside `create-prd`, `create-architecture`,
  `create-project`, and `create-docs` for the four doc sets), with
  **greenfield/brownfield/amend modes exactly like
  `create-prd`**; brownfield reverse-engineer is one mode. On a brownfield repo it
  **reverse-engineers the living-requirements doc set from the FULL existing
  codebase + docs**, the requirements-layer analog of create-prd's brownfield PRD mode
  (`create-prd/SKILL.md`) and create-architecture's brownfield architecture mode
  (`create-architecture/SKILL.md`). Populates the **existing `docs/requirements/*.md`
  per-feature-area living-requirements format** (the same files `/acs:docs-sync` writes —
  one requirements doc set, not two) with **code-cited, DRAFT / human-confirmed**
  requirements via an **interactive-confirm** flow (mirrors create-prd brownfield):
  every extracted requirement carries a code-evidence citation, and any feature area
  the skill cannot ground is surfaced as an open point, never invented (**C-22**).
  Runs **standalone** — no hard PRD/architecture dependency — but is
  **architecture-aware**: when an architecture doc set exists, it uses the
  container/component views to enumerate feature areas for a better decomposition.
  Fills today's gap: requirements are only ever populated **incrementally by
  `/acs:code`** ("Merge the ticket's acceptance criteria … into the touched feature
  area's file") — there is **no way to bootstrap a
  requirements baseline** for a brownfield acs adoption. Completes the
  "reverse-engineer the doc set when adopting acs on an existing repo" story alongside
  create-prd (PRD), create-architecture (architecture), and `/acs:standardize-project`
  (standards/config/tooling). **MECHANISM** (exact CLI flags, extraction algorithm,
  per-file section structure, pipeline sequencing details) is **deferred to the
  implementing epic's design phase** (mirrors every other deferral in this PRD).
  Traces **G37** (+ the Solo-developer / Tech-lead brownfield-onboarding personas).
  Pairs with new constraint **C-22**. See roadmap **M3 Wave 4 — shipped v0.4.4**.
- **Org-level enforcement policy (organization & department layers).** acs gains an
  ordered **policy-source chain** above today's user + team(project) layers so an
  organization (and, optionally, a department/sub-group) can define both **shared
  defaults** (overridable convenience config — doc paths, models, tracker, formats:
  resolved most-specific-wins, extending the existing cascade) and **enforcement
  mandates** (non-overridable floors — required convention/security/standards checks:
  a repo may tighten but never loosen, may not self-exempt, and exemptions are granted
  only at the org layer, time-boxed and audited). Because a CI gate sees only the
  checked-out repo and the cascade is most-specific-wins, the enforceable part **cannot
  live in a developer-home or repo-editable file** — it must come from an org-controlled,
  non-overridable source and/or inverted floor precedence, and every effective rule
  exposes its **provenance** (which layer, who may change it). Adding the layers is
  **additive and non-breaking**: with no org source configured, resolution is identical
  to today. Connects to G10 (when the standards doc layer ships, org policy can mandate
  conformance as a floor). Traces **G12** (+ the new Org/Platform-admin persona).
  *(Proposed — the MECHANISM (cascade extension vs GitHub org rulesets / org-required
  workflows vs a versioned policy pack the repo cannot edit; the non-overridable mandate
  encoding) is deferred to a future design epic / ADR, per Constraints.)*
- **Org-scale settings & workspace distribution** — extends the **Org-level enforcement
  policy** Could-have above with the *defaults* half: an org-controlled source
  distributes shared non-enforcement defaults + a workspace convention across the full
  **org → department → project** cascade, resolved most-specific-wins (a repo may
  override a default), additive and non-breaking. Traces **G24** (extends **G12**: G12
  is the non-overridable mandate/floor half, this feature is the overridable
  defaults/distribution half — no restatement of G12's enforcement floor). **MECHANISM**
  deferred to the org epic's design phase / an ADR (same deferral as C-6).
- **Org/department-shared context lifecycle** — org/department shared, versioned/pinned
  context doc sets (standards/principles/similar) that projects consume at a pinned
  version; acs verifiers surface drift + provenance. Builds on the org/department layer
  (the feature above) and the principles/standards doc-set work (G10 features). Traces
  **G28** (+ the Org/Platform-admin persona). MECHANISM deferred to the implementing
  epic's design phase.

- **Multi-runtime support — OpenAI Codex CLI as an acs pipeline runtime** — the acs
  gated pipeline (ordering/gating, TDD, coverage hard-fail, the 15-dimension review
  loop, resumable workspace state, audit trail, merge readiness) becomes runnable on
  **OpenAI Codex CLI** in addition to Claude Code, so a team standardized on Codex CLI
  can adopt acs without switching agent runtimes. acs stays authored and distributed
  as a Claude plugin; this adds a **second execution runtime for the pipeline**, not a
  second product. The **MECHANISM** — how the Claude-Code-specific mechanisms map onto
  Codex CLI (hook gating, the per-skill reflection-subagent protocol,
  skill/agent dispatch, per-role model/effort config; the session-transcript
  token measurement once on this list was removed by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md)) — is
  **deferred to a dedicated future multi-runtime epic's design phase**, mirroring how
  this PRD defers the Notion/remote-docs and org-policy mechanisms. That design MUST
  account for documented Codex-platform constraints rather than assume a 1:1 mapping:
  Codex exposes **no skill-invocation hook matcher and no `SessionEnd` event**, its
  `PreToolUse` is a **guardrail, not a complete enforcement boundary** (so pipeline
  gating is best-effort unless deployed as org-managed `requirements.toml` hooks), and
  Codex spawns subagents **only on explicit request** via a different custom-agent
  format — so the reflection cycle is a genuine runtime divergence, not a thin shim. The
  deterministic layer is already stdlib-only Python (Portability NFR), which is the
  portable substrate this builds on. Traces **extended G6** (runtime portability).
  **Lowest-priority Could-have — sequenced after the v0.4.x waves ship, with a
  tentative version home at v0.5.0** (see roadmap M4 — v0.5.0): not started, designed,
  or ticketed until the v0.4.x waves ship; it does not compete with the v0.4.x-wave
  epics for capacity. *(Proposed — the MECHANISM is deferred to the multi-runtime epic's design
  phase / an ADR, per Constraints. Reverses the prior acs "non-Claude-Code runtimes"
  Won't-have — see Reversal note (MAR-2) in Out of scope; the separate GitLab/Bitbucket
  non-GitHub-forge Won't-have is reversed independently — see the acs Could-have
  "Non-GitHub forges (GitLab/Bitbucket) support" below and the Reversal note (MAR-71) in
  Out of scope.)*
- **Non-GitHub forges (GitLab/Bitbucket) support** — the delivery pipeline (tracker
  import/sync, PR flow) targets GitLab/Bitbucket in addition to GitHub, extending the
  Two-way tracker sync Should-have (above) to the additional forges. The **MECHANISM**
  (forge API/auth mapping, MR-vs-PR semantics) is **deferred to the forge epic's design
  phase**, mirroring the Notion/multi-runtime deferrals. **Tentative version home:
  v0.7.0** (see roadmap M6 — v0.7.0). Traces the Two-way tracker sync Should-have goals
  (above) + extended **G6** (portability). *(Reverses the prior acs "non-GitHub forges"
  Won't-have — see Reversal note (MAR-71) in Out of scope.)*

**Won't have (now)** *(acs feature scope)*
- Non-Notion remote docs providers (Confluence, Google Docs, SharePoint) — Notion is the only named remote provider; general CMS / doc-graph re-architecture is out of scope; bidirectional Notion→repo editing is out of scope now (authoritative-remote means Notion is the system of record with no repo copy, not a two-way file sync).
- Automatic downgrade of a ticket's complexity/supervision tier without explicit user confirmation — tiers are always user-confirmed; the system never silently reduces rigor.
- Claude Code plugin LSP servers (`.lsp.json`), background monitors (`monitors.json`), and `bin/` PATH executables — evaluated (MAR-82) and not adopted as acs features. **LSP** is an anti-fit: it breaks the G6 zero-install/language-agnostic portability guarantee (Portability NFR) and is redundant with Claude Code's official LSP plugins. **Background monitors** are session-scoped and overlap already-planned work — the `/acs:test` closed-loop (v0.3.8) and Scheduled background tracker sync (v0.7.0) Could-haves — so they are at most a deferred mechanism of those items, not a new feature. **`bin/` PATH executables** sit below PRD altitude: an internal helper-invocation mechanism with no user-facing change that would not serve the deliberately install-free CI path (Portability NFR). Revisit only if a concrete acs need appears.
- **GMS-built desktop app / agent host** — rationale: vendor velocity; this
  would be a **5th runtime anti-pattern** (the runtime surface today is already
  Claude Code + Codex CLI; a GMS-built host multiplies runtime coupling rather
  than reducing it, contrary to the Portability NFR). The tabp-on-Cowork
  precedent stands: build feature content on an existing host, never the host
  itself.
- **GMS-built coding SaaS for developers** — rationale: vendor surface; the
  **headless runner (G34) is the internal delegation service** — it, not a
  hosted coding product, is how unattended delivery gets triggered. Editors
  stay plural (any runtime a consumer already uses); forge-level enforcement
  (G9, G12) is what makes that heterogeneity safe, not a GMS-operated SaaS.
- **Per-department bespoke agent stacks** — rationale: **one shared core**.
  The org-structure goals (G23, G24) already provide department-level
  cascading defaults and shared delivery state; a department building its own
  agent stack instead of consuming the shared acs core would fragment the
  conformance chain. Frontend + skill content vary; the pipeline core does not.

### Feature: tabp *(RETIRED — team demo, superseded by an external consumer product; see the MAR-97 Reversal note in Out of scope)*

**What tabp was:** a recruiting/talent-screening plugin running in both Claude
Cowork and Claude Code. Its Must-have capability was **screen-cvs** — screen a
CV or a batch against a job description, producing evidence-based
Met/Partial/Missing per-requirement judgments, a weighted 0-100 match score, a
Strong/Moderate/Weak band with a Recommend/Hold/Reject recommendation, and an
inline summary + two-sheet Excel scorecard (one Sonnet subagent per CV, Opus
synthesis). It also shipped `tabp settings.json` (configurable models + CV/JD
folder paths), `.tabp/` workspace state (run history, per-screening archive,
atomic writes + spin-lock), the `/tabp:usage` skill (per-run cost/time/token
metrics), resumable runs, and an always-on verifier-as-gate
(`screen-verifier-subagent.md`, capped at N=3 remediation attempts). Its
namespace rule (never `.acs/`/`acs:` prefixes; canonical forms `.tabp/`, `tabp
settings.json`, `/tabp:usage`) and its engineering-rigor NFR (coordinator-plus-
subagents, reflection/self-verification, structured JSON state, source-grounded
evidence, decision recording) are historical record only.

**Why retired:** tabp was built and run as a **team demo** of talent
screening; it is no longer used. Its CV-screening capability is **superseded
by the external commercial consumer product** (an agentic hiring SaaS) that
acs now delivers as a consumer repo — see **G30** and the Vision's
external-consumer-product context — rather than by a marketplace plugin.

**Superseded by:** the external consumer product (unnamed in this PRD; see the
MAR-97 Reversal note). tabp's Should-have items (rich Claude artifact,
recruiter sign-off UX, Claude Cowork-runtime verification) and its Won't-have
(ATS integrations, automated hiring decisions) are retired along with the
feature and are not carried forward as acs or marketplace work.

**Git-history pointer:** the full pre-retirement feature text (Must/Should/
Won't-have bullets, the namespace rule, and the engineering-rigor NFR) is
preserved in this file's git history as of the MAR-97 amendment commit. The
plugin itself was deleted from disk on 2026-09-16 (see the MAR-97 Reversal note
in Out of scope), so `plugins/tabp/` is git history too — as are ADRs 0023-0027,
which remain in the tree, re-statused **Superseded**.

## Product-level NFRs

These NFRs apply across all marketplace features. Each feature realizes them through
its own mechanisms (acs via stdlib Python + hooks; future plugins via their own patterns).

- **Determinism where possible**: ordering, gating, state writes, id allocation are scripts, never prose; gates fail closed.
- **Portability**: hooks and helpers are stdlib-only Python ≥ 3.9; no network dependencies of their own. `/acs:setup` Step 1 runs a toolchain preflight — it detects the tools acs leans on (`git`, `python3`, `gh`, `pre-commit`) and names each missing one with its install hint, so onboarding surfaces a gap up front rather than mid-pipeline; the convention checker stays stdlib-only so no acs install is needed on the CI runner. Runtime coupling is **isolated**: the deterministic layer (gating, state, id allocation, metrics, convention checks) stays runtime-agnostic stdlib-only Python so the acs pipeline can target a second agent runtime (e.g. OpenAI Codex CLI) without rewriting that core; runtime-specific glue (hook dispatch, subagent protocol) is the only part that varies per runtime (mechanism deferred to the multi-runtime epic).
- **Auditability**: every state file human-readable (pretty JSON), append-only run history, archived not deleted.
- **Safety**: no secrets in settings (CLIs own auth); locks prevent cross-session corruption; stale locks reported, never stolen.
- **Cost transparency** *(retired by [ADR 0104](../architecture/adr/0104-no-usage-dashboards-no-usage-recording.md))*: acs records no tokens, time totals or dollar figures — spend and usage are read where Claude Code reports them (`/cost`, the console, its usage exports). It was: tokens/time per run, rolled up per ticket and repo — measured, never self-reported, with no dollar figure since [ADR 0103](../architecture/adr/0103-no-status-line-no-cost-metering.md).
- **Graceful degradation of the conformance chain**: the chain is **PRD (when present)
  → architecture (when present) → standards → design → code**; each present
  level is verified against the present level above it, and a **missing upstream
  artifact makes only its own trace step N/A — never a hard block**. The pipeline's
  gates (ordering, TDD, coverage, review, audit, merge readiness) **fail closed
  regardless** of how many upstream docs exist.
- **Verifier-as-gate with path-driven depth (autonomous-first)**: the verifier
  subagent is the **in-loop quality gate on every delivery path** — it always
  runs; the human-in-the-loop checkpoint is the PR review, not an inline
  approval. What scales with the path is the **iteration ceiling and the
  review's shape**, not whether the verifier runs: `trivial` and `small` get a
  single verifier pass plus at most one iteration on its findings (cap 2) and
  the single-subagent 15-dimension review; `standard` and `complex` get the
  up-to-3-iteration loop and all 16 dimensions — **Regression-risk
  (git-history)** is the one the cheap paths skip — with `complex` alone running the 16-dimension, multi-lens review:
  4 parallel lenses and an adversarial merge pass. e2e runs where configured.
  The
  code TDD/coverage gate **always** runs in full on every path and is never
  trimmed by the path. Gates fail closed — the gate is never the thing dropped.
  (Composes with "Graceful degradation of the conformance chain" above:
  path-driven depth scales *process volume*, the chain's gates still fail
  closed.)

  The path is judged ONCE, from `plan.md`, and never moves: ADR-0095 retired
  `verify_depth`, the mid-flight escalation that re-selected it upward, and the
  user-confirmed de-escalation that was the only way down. A judgement that
  turns out wrong is caught by the verifier's blocking `path audit` dimension
  and remedied by a **replan** (`stop_reason: plan_superseded`, routed back to
  `/acs:create-impl-plan` by `ship.yaml`'s `on_replan` edge) — never by
  re-routing a run already half-finished at another rigor.
- **Deterministic apply-tier executors**: apply-tier skills (create-ticket, create-pr,
  merge-pr) have deterministic executors with judgment front-loaded into
  clarification/gates; they do **not** need an iterating plan-execute-verify reflection
  loop. create-ticket's structural checks (schema-completeness, link bidirectionality)
  are a **script check, not an LLM verifier**. *(Amended by
  [ADR-0138](../architecture/adr/0138-breakdown-ticket-and-typed-ticket-authors.md):
  create-ticket's draft is now written by a type author and judged by a
  reviewer before the user confirms it; its materialisation stays a
  deterministic script sequence, and `breakdown-ticket` is the inline
  apply-tier skill that mints children.)*
- **Message-validation / per-send performance**: XML message validation runs
  **in-process** by default — `validate_xml.py`'s `validate_structurally()` (pure
  stdlib `xml.etree`, raised to XSD-equivalent coverage) is the fast path and spawns
  **no subprocess per send/receive**; a `validate_batch()` API validates a list in one
  in-process loop. `xmllint` is invoked **opt-in only** when `ACS_XML_AUTHORITATIVE=1`
  (and `xmllint` is on PATH and the XSD is present); its absence never blocks (MAR-61).
  Clarifications are **batched** at the coordinator level — when ≥ 2 are open they are
  presented in one grouped `AskUserQuestion`, each answer recorded as its own
  `clarify.py` entry.

## Constraints & assumptions

- **acs feature (runtime, revised MAR-2):** Claude Code is the **primary / today-shipping** runtime for the acs pipeline (Claude Code plugin API — skills/agents/hooks as documented). acs is **no longer Claude-Code-only**: **OpenAI Codex CLI is a supported pipeline runtime** (Could-have; see Features), so the pipeline targets **≥ 1 of an open set of agent runtimes** rather than Claude Code exclusively. The deterministic layer stays runtime-agnostic stdlib-only Python (Portability NFR); the runtime-specific MECHANISM (hook gating, reflection-subagent protocol, skill/agent dispatch on Codex CLI) is **deferred to the multi-runtime epic's design phase**. Different features may still target different runtimes (historical precedent: the retired tabp feature targeted both Claude Cowork and Claude Code).
- Delivery is git + GitHub PRs (`gh` assumed); correctness must be checkable by automated tests for the strong-fit domains (see `docs/requirements/README.md`, Target domains).
- Subagents cannot interact with the user — all user interaction happens in coordinators (drives the `needs_input` handoff design).
- **acs feature — brownfield standardization is additive-only (C-2).** *(Moot since [ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md) removed `/acs:standardize-project` and `/acs:create-project`; the no-restructure guardrail below stands.)* `/acs:standardize-project` operates on an existing repo by ADDITION only: it adds principles/standards docs, config, and missing readiness tooling (coverage/CI/pre-commit/e2e — including scaffolding a repo-side e2e CI workflow/runner only; wiring the resulting check into branch protection stays `/acs:setup`'s job, Decision D1), and it MUST NOT move, rename, delete, or rewrite existing source files. **The e2e layer stays OPT-IN: a repo with `tests.e2e` unset has no e2e suite and no e2e merge gate; the gate is configured only on explicit opt-in.** Structural gaps versus the architecture project-structure target are surfaced as recommended follow-up tickets for the user to decide on — never executed as an automatic restructure. This guardrail is deliberate: a wholesale-restructure mandate is explicitly out of scope (it is the over-engineering this product reset once before — see Out of scope). The greenfield/brownfield split is fixed: `/acs:create-project` is greenfield-only and refuses on any repo with substantive sources; brownfield onboarding is `/acs:standardize-project`'s job (C-1).
- **tabp feature — *(RETIRED — see the MAR-97 Reversal note in Out of scope)*.** tabp ran
  in both Claude Cowork and Claude Code as a fuller plugin; inputs were read from the
  project folder (in Claude Code the folder need not be a git repo; dual-runtime
  driven by MAR-40), falling back to chat attachments; the screen-cvs capability
  used one Sonnet subagent per CV with Opus synthesis; outputs included a two-sheet Excel
  scorecard and a per-run `.tabp/` archive. Historical record only — see the retired
  tabp feature stub above.
- **acs feature — doc-set storage & docs backend (MAR-48).** Doc producer skills today find their doc sets in the repo (no path keys — [ADR-0102](../architecture/adr/0102-documents-are-found-not-configured.md)) and deliver **docs-only PRs to the repo** — that is how review + Git-auditability work. Configurable external-local paths and remote backends change that delivery/audit model. **Requirement:** reviewability + auditability are preserved per configured backend — *mirror/publish* and *external-local* keep a reviewable diff / repo PR (repo stays source of truth); *authoritative-remote* uses backend-native review/audit (Notion is the system of record). **Deferral:** the MECHANISM (Notion API/auth, markdown→blocks mapping, PR-less vs sync delivery, per-mode review/audit) is deferred to the future Notion/remote-docs epic's design phase, mirroring how this PRD already defers tabp's mechanism. Auth via external CLI/integration; **no secrets in settings** (consistent with the `tracker.provider` precedent and the Safety NFR). The local filesystem backend with external/absolute paths was the near-term committed deliverable (superseded by ADR-0102); the Notion/remote backend is future + deferred.
- **acs feature — tracker-first is graceful degradation, not a parallel pipeline (C-5).**
  Tracker-first / PRD-optional mode reuses the **one existing gated pipeline** (same
  gates, TDD, coverage, review, audit, merge readiness); it is **not** a second
  workflow. acs **never auto-authors a PRD/roadmap/architecture** — reverse-bootstrap
  is **opt-in** (Could-have) and off by default. The conformance chain degrades
  gracefully: **PRD (when present) → architecture (when present) → standards → design
  → code**; a missing upstream artifact makes its trace step N/A, never a hard
  block. This guardrail is deliberate — a parallel "tracker pipeline" or
  auto-PRD-generation would repeat the abandoned MAR-16..24 over-engineering (see Out
  of scope).
- **acs feature — org enforcement uses an org-controlled, non-overridable source; layers are additive (C-6).** Org-level *defaults* extend today's most-specific-wins cascade (a new org source resolved below user, fully overridable). Org-level *mandates* are the opposite: because a CI gate sees only the checked-out repo (the convention checker reads the committed project `.acs/settings.json`, not a developer home dir) and the cascade is most-specific-wins (a repo layer would silently override an org layer), an enforceable org mandate MUST come from an org-controlled source the repo cannot edit and/or use inverted **floor** precedence (repo may tighten, never loosen), with exemptions granted only at the org layer (a repo cannot self-exempt from a mandate) and every effective rule carrying provenance (which layer it came from). Introducing org/department layers is **additive and non-breaking**: with no org source configured, resolution is identical to today's user + team(project) behavior. Floors **compose down the org → department → project hierarchy** — a department may tighten the org floor, a project may tighten both, none may loosen an inherited floor; exemptions are granted only at the layer that owns the mandate. The MECHANISM (cascade extension vs GitHub org rulesets / org-required workflows vs a versioned policy pack) is deferred to a future design epic / ADR (this PRD states the WHAT).
- **acs feature — rigor is one judgement made from the plan; default is full rigor; cheap paths are earned, not opted into (C-7, amended by ADR-0095).** C-7 originally set the complexity/supervision tier **once, user-confirmed, at create-ticket**, alongside `docs_only` and following that exact precedent (a confirmed flag gating downstream skills), with the TRIVIAL/SMALL fast lanes **opt-in** so rigor was never silently dropped. ADR-0095 keeps the guarantee and moves the decision: rigor is chosen ONCE, by `/acs:ship`, from `plan.md` — the first artifact that names the files, the tests and the surfaces — and recorded on `pipeline-state.json` with the sentence that decided it. A cheap path is therefore something a plan EARNS on the evidence, not a flag a user ticks in advance; the default when no path is recorded is `standard`. The code TDD/coverage gate and the in-loop verifier gate both run on every path (autonomous-first); what the cheap paths make conditional is the **iteration ceiling** and the **review's shape**, never whether a gate runs. `docs_only` remains a user-confirmed flag on the ticket and is unaffected. Cross-reference: the Out of scope section records that silently reducing rigor is out of scope, which this strengthens — there is no longer any mechanism, silent or otherwise, that lowers a run's rigor once it has started.
- **acs feature — release versioning is additive to the existing roadmap/release model; the cut mechanism is deferred (C-8).** Modeling release versions as first-class planning units is **additive and non-breaking**: the roadmap already labels milestones with versions (e.g. "M3 — v0.4.0") and that labeling stays valid; this amendment adds an explicit version → milestone/epic mapping and a capability to cut a release — it does not restructure the existing milestone tracks. The **release-cut mechanism** (new skill name/shape, version-object schema, changelog-aggregation source, tag/GitHub-release implementation, and its coupling to the existing `marketplace.json`/`plugin.json` version-bump + Release workflow described in the README) is **deferred to the implementing epic's design phase / an ADR**, mirroring the Notion/org-policy deferrals above. Auth stays via `gh` (no secrets in settings — consistent with the Safety NFR).
- **acs feature — guided architecture selection is select/refine over an acs-shipped catalog; it never overrides the user's decision, and the catalog source-of-truth is deferred (C-9).** The catalog **augments** `/acs:create-architecture` — it offers a pre-filtered/ranked shortlist across the four categories, and the **user still owns the final selection** (decision-support framing, consistent with the human-owns-requirement-decisions Vision). It **adds no new doc set** and does not change the architecture doc-set outputs. The **catalog source-of-truth and the selection/ranking UX are MECHANISM — deferred to the implementing epic's design phase.**
- **acs feature — tracker/PR metadata sync is additive over the existing sync, and the value source-of-truth is deferred (C-10).** Setting PR assignee/reviewers and the intermediate ticket-Status transition is **additive and non-breaking**: create-ticket already fills Type/Status/Labels/Assignee/Milestone and merge-pr already sets Status→Done; this amendment adds the missing PR-side metadata and the in-review status transition, and NEVER reduces or reorders existing sync behavior. The PR **assignee is decided** — always the PR author (the authenticated `gh` user who runs the pipeline); the **value source-of-truth for the other fields** (which reviewers; which Project Status option maps to "in review"; the priority/story-points/parent field-to-column mapping) is **MECHANISM deferred to the implementing epic's design/spec phase**. A field with no resolvable value is skipped as expected data (mirrors the create-ticket null-assignee rule), never a hard block. Auth stays via `gh` — **no secrets in settings** (Safety NFR).
- **acs feature — team-shared state is additive, honors the Safety + Auditability NFRs, and its mechanism is deferred (C-11).** A shared workspace / shared allocation authority for team delivery state (G23) **must not** weaken the "stale locks reported, never stolen" rule or the append-only/never-deleted audit invariant (Product-level NFRs above); with **no shared source configured, behavior is identical to today's per-user local workspace** (additive/non-breaking, mirrors C-6/C-8/C-10). The org-distributed defaults source (G24) is a *default* layer — overridable per repo — distinct from a **G12** *mandate*, which a repo cannot loosen. **MECHANISM** (shared-mount vs synced workspace vs tracker-as-id-authority vs a shared counter service; the org source's distribution transport) is **deferred to the implementing epic's design phase / an ADR**, mirroring the C-6/C-8/C-9/C-10 precedent.
- **acs feature — the delivery path is judged once and never re-decided in flight (C-12, replaced by ADR-0095).** C-12 admitted a mid-flight lane re-decision that **extended** C-7 without replacing it: automatic, upward-only and sticky on an observed higher-stakes/larger signal, with automatic downgrade out of scope and a user-confirmed de-escalation permitted. Its MECHANISM — the signal set, the detection point, stage re-entry, and how a de-escalation is requested — was deferred to the implementing epic and delivered as MAR-57/106/107/108. ADR-0095 removes the constraint rather than refining it: judging from the plan means there is no early guess left to correct, so the escalation triggers, the escalation ledger and the de-escalation writer are all gone. What remains is the property C-12 was protecting — a run is never verified at less rigor than its content demands — now enforced by the verifier's blocking `path audit` dimension, whose remedy is a **replan** rather than a mid-run raise. `record_delivery_path` refuses to move a ticket already on a path, so "sticky" is now a refusal rather than a convention.
- **acs feature — invoker-scoped merge governance preserves ADR-0028's safety model; the invocation-source signal is deferred (C-13).** The readiness gate + branch protection remain the two independent brakes unchanged (ADR-0028 m1/m2/m3/m4); this narrows ONLY the require-APPROVED fallback (m6) from "all invocations" to "agent invocations," which is exactly the narrowing ADR-0028 line 47 anticipates once a reliable invocation-source signal exists. Out-of-band reconciliation is additive — a repo that never merges out-of-band sees no change. **MECHANISM** (the invocation-source signal, out-of-band detection + reconciliation) is **deferred to the implementing epic's design phase / an ADR update**. Serves G26.
- **acs feature — brownfield coverage policy is additive; the policy mechanism is deferred (C-14).** With no coverage-policy config set, behavior is byte-identical to today's single repo-wide `tests.coverage` hard-fail (additive/non-breaking, mirrors C-6); the ratchet/per-path policy still fails closed (never silently waived — consistent with G3 and the Verifier-as-gate NFR). **MECHANISM** (ratchet vs per-path, key shape, baseline storage) is **deferred to the implementing epic's design phase**. Serves G27.
- **acs feature — amendments archive evidence, they do not inline it (C-15).** Historical/validation evidence goes to **appendix/history docs**, not inline in goal/feature cells (cells state goal + metric only, evidence linked); this makes **G29** durable. **Phasing:** applies to new/amended content; the pre-existing inlined-evidence backlog is remediated by the separate content-preserving restructure follow-up, not this amendment.
- **acs feature — the external consumer product is a consumer repo, not a marketplace plugin; no pipeline fork (C-16).** The external commercial consumer product (an agentic hiring SaaS) that acs delivers per **G30** is treated exactly like any other consumer repo acs runs against — it is **not** an entry in `marketplace.json`, not a catalog plugin, and not designed or built inside this repo. acs delivers its codebase through the **standard gated pipeline**, with **no consumer-specific pipeline fork or special-cased skill/gate behavior** (mirrors the "one pipeline, not a parallel workflow" discipline already used for tracker-first delivery, C-5). This repo's own dogfooding and that consumer's delivery are two separate consumer repos running the same acs pipeline, not two products.
- **acs feature — full eval coverage is additive over the shipped harness; the local-only, artifact-not-prose discipline and the pre-release paid gate are preserved (C-17).** Full-eval-coverage work (G31/G32) **extends** the shipped E1 harness and its per-plugin `evals/behavioural/<plugin>/` seam; it does **not** move evals into CI (behavioral/LLM evals stay local-only; the manual pre-release paid gate is acs-evals' paid tier (G32(iii)), this repo's own per-ticket paid gate having been retired in MAR-579) and does **not** change the artifact-not-prose assertion rule. With no new scenarios added, behavior is identical to today (additive/non-breaking, mirrors C-6/C-14). **MECHANISM** (exact scenario list, coverage-ratio reporting surface, namespace-isolation check implementation) is **deferred to the implementing epic's design/spec phase**.
- **acs feature — headless runner safety invariant, NORMATIVE (C-18).** Unattended execution **ALWAYS** runs the **`complex` delivery path** — **no configuration and no plan-based judgement can put an unattended run on a cheap path** — and **always stops before `/merge-pr`**. This composes with (does not weaken) the Verifier-as-gate NFR (above), **C-7** (rigor judged once, from the plan), and the existing `/acs:ship`-stops-before-merge rule. It is a **floor no judgement can bypass**, mirroring the load-bearing-surface floor in the Complexity-adaptive delivery feature above. Serves **G34**. **MECHANISM** (how the runner forces the path, trigger auth) is **deferred to the implementing epic's design phase**.
- **acs feature — the operating model is a role/decision-rights artifact, not a hiring/titles doc; role gates live at the forge (C-19).** The five-seat AI-native operating model (above) describes **decision rights over the conformance chain**, not headcount or job titles; concrete hiring/titles remain out of scope (see Out of scope). Role **enforcement** (who may approve, merge, or sign off) lives **at the forge** (CODEOWNERS, branch protection, org rulesets — **G9**, **G12**), **not inside acs skills** — acs itself stays role-agnostic; the forge is the gate. **Additive:** with no operating-model roles declared, acs behavior is unchanged.
- **acs feature — every acs skill is consumer-repo-general and settings-driven; generalizes C-16 (C-20).** Every acs skill operates on the invoking **consumer repo** via `.acs/settings.json` and **NEVER hardcodes THIS marketplace's own layout or artifacts** — `.claude-plugin/marketplace.json`, `plugins/acs/.claude-plugin/plugin.json`, the acs `source.ref`, `plugins/acs/CHANGELOG.md`, the `release.yml` workflow, or the `main` branch name. This **generalizes C-16** (above): C-16 forbids only a consumer-specific pipeline fork / special-cased skill for the external product; C-20 is the blanket rule that **no skill is marketplace-special-cased**. **Motivating deviation (recorded):** the release-cut (**G17**) was implemented marketplace-hardcoded (MAR-129, PR #251, held unmerged); C-20 requires it be re-scoped **settings-driven** via a NEW `.acs/settings.json` `release` block (version-artifact paths + bump rule, changelog path, tag format, base branch, publish driver), with **this marketplace as one configured PROFILE** and a consumer product repo pointing its release block at its own version artifacts + CD. **Invariants preserved:** the repo-agnostic CORE (archive-authoritative changelog draft + coverage report + human-merge safety gate) and the **"acs never tags/publishes itself"** invariant are unchanged. **Reconciles G33**'s "the release tag triggers the consumer repo's own CD" model. **MECHANISM** (the exact `release` settings-schema shape) is **deferred to the release epic's design phase**; a companion enforceable **PRINCIPLE** (verifier-checked via the conformance chain) is authored separately via `/acs:create-principles`. **Additive/non-breaking:** existing skills already satisfy this rule; only the release skill needs re-scoping.
- **acs feature — the generated-doc validity gate is additive over today's soft check + the marketplace-only lint; the lint/readability MECHANISM is deferred (C-21).** Today the skill verifier check is a soft "syntactically plausible" prose note (`create-design/SKILL.md`) plus a **marketplace-only** pre-commit/CI `mermaid-lint` hook (`.pre-commit-config.yaml`, `tests/acs/mermaid_lint.py`) that lints only this marketplace's own committed docs; **G36** promotes this to a **verifier-enforced, consumer-general** gate that travels with the skill to any consumer repo (mirrors **C-20**). With no diagrams emitted and no doc produced, behavior is unchanged (additive/non-breaking, mirrors C-6/C-8/C-10/C-14). **Does not restate G29/C-15:** G36/C-21 own the diagram-validity + structure-conformance half; G29/C-15 keep the micro-readability (line-length/cell) half. **MECHANISM** (which lint; whether `mermaid_lint.py` is promoted into the plugin as the shared helper the verifiers import; the exact structure-conformance check shape) is **deferred to the implementing epic's design phase**. Serves **G36**.

- **acs feature — brownfield requirements extraction produces DRAFT, human-confirmed requirements; additive/opt-in only; the mechanism is deferred (C-22).** Reverse-engineered requirements are a **DRAFT baseline the user MUST review and confirm** — never authoritative without human review (mirrors create-prd's brownfield reverse-engineer discipline and the C-5 "acs never auto-authors … without opt-in" guardrail). Extraction is **opt-in and additive**: it only bootstraps a requirements set where one is absent/incomplete; it **never overwrites human-authored requirements** or fabricates a behavioral contract the code does not evidence — **every extracted requirement carries a code-evidence citation**, and any feature area it cannot ground is surfaced as an **open point** rather than invented. With **no extraction invoked, behavior is byte-identical to today's incremental `/acs:code` population** (additive/non-breaking, mirrors C-6). **MECHANISM** (exact CLI flags, extraction algorithm, per-file section structure, pipeline sequencing details) is **deferred to the implementing epic's design phase**. Serves **G37**.

- **acs feature — doc citations are RELOCATED, not DELETED; G37 + C-15 preserved; mechanism deferred (C-23).** The human-facing doc bodies in `docs/architecture` + `docs/requirements` are decluttered by **moving code-evidence citations/sources to a machine-facing sidecar/appendix**, NOT by deleting them — **G37's 100%-code-cited contract** (the G37 metric) and its **DRAFT / human-confirm markers (C-22)** are **unchanged**: citation coverage stays **100%**, only relocated (mirrors the C-15 "archive evidence, don't inline" precedent). Additive/non-breaking: with the feature off, docs are byte-identical to today. **MECHANISM** (sidecar file vs appendix section, per-skill scope, which producer skills go blocking) is **deferred to the implementing epic's design phase** (mirrors C-15/C-21). Serves **G38**.

- **acs feature — configurable design templates mirror `pr_description_template`; additive; mechanism deferred (C-24).** `formats.design_template` resolves a built-in name / `.acs/templates/<name>.md` / absolute path — **identical resolution to `formats.pr_description_template`** — with a required-sections companion **defaulted from the template** (mirrors `enforcement.pr_description_sections`, since retired by ADR 0106). Consumer-general (**C-20**): any consumer supplies its own template. Additive/non-breaking: **absent key = today's built-in default, byte-identical** (mirrors C-6/C-8). Because `formats` is `additionalProperties:false` in the settings schema, the new key must be **declared in the schema**, not free-formed — but that, and how the configurable template reconciles with create-design's existing hardcoded `required_sections`, is **MECHANISM deferred to the implementing epic's design phase**. The spec-document companion of this key pair was withdrawn when spec authoring folded into `/code` (**ADR 0066**). Serves **G39**.

## Out of scope

Visual/UX-judged work without an automatable test strategy, hardware-in-the-loop
testing, model training pipelines, registry distribution beyond the GitHub URL.

Per-plugin separate PRDs and per-plugin acs configuration are out of scope — this
single `prd.md` covers the GMS Marketplace product and all its plugin features. The
MAR-17 restructure (separate per-plugin PRDs) was abandoned. **tabp is now retired**
(see the MAR-97 Reversal note below), and its physical removal — deleting
`plugins/tabp/**`, the tabp eval suite, and the tabp `marketplace.json` entry, plus
any tabp-coupled CI version logic — was carried out on **2026-09-16** by the
follow-up delivery ticket this PRD recommended. There was no tabp-coupled CI
version logic left to remove. This PRD and the roadmap keep their tabp sections as
the frozen historical record.

Automatic wholesale repository restructuring is out of scope. acs never
moves or renames existing source on its own initiative (C-2 above; the
additive `/acs:standardize-project` it was written for was removed by
[ADR 0118](../architecture/adr/0118-discovery-design-development-phases.md)). Re-laying-out an
existing codebase to match the architecture project-structure target is a
human-decided follow-up, surfaced as recommended tickets — not something acs
performs automatically. This guardrail exists to avoid repeating the abandoned
MAR-16..24 over-engineering reset.

A general CMS / document-management product or a doc-graph re-architecture is out of
scope — this is a bounded config + pluggable-backend capability only. Remote docs
providers other than Notion (Confluence, Google Docs, SharePoint, etc.) are out of
scope now — Notion is the only named remote provider; others are Won't-have (mirrors
the acs Features Won't-have). Bidirectional Notion→repo editing (treating Notion edits
as the inbound source that rewrites repo files) is out of scope now; the
authoritative-remote mode means Notion is the system of record with no repo copy, not
a two-way file sync.

**Auto-authoring product docs from a tracker is out of scope.** Tracker-first mode
never generates a `prd.md`/roadmap/architecture automatically; reverse-bootstrap
(seeding those from imported tickets + codebase) is an **opt-in Could-have** the user
must invoke. Tracker-first / auto-authoring applies to the supported trackers only
(GitHub Projects via `gh`); **this tracker-first / auto-authoring scope
stays limited to those trackers** (GitLab / Bitbucket are not additional tracker-first
sources here). This is distinct from GitLab/Bitbucket as a **general delivery-forge
target** (tracker import/sync, PR flow), which is now a **Could-have** (MAR-71) with a
tentative v0.7.0 home — see the acs Could-have "Non-GitHub forges (GitLab/Bitbucket)
support" and the Reversal note (MAR-71) above.

**Reversal note (MAR-35):** this amendment reverses the prior "tabp is skills-only"
product decision that was previously stated in this PRD and in MAR-26 design C-arch-5
(skills-only plugin shape). tabp remains a **FEATURE of the one GMS Marketplace
product** — a fuller feature, not a separate product. This does NOT re-introduce the
abandoned MAR-17 per-plugin-sub-product / separate-per-plugin-PRD approach. The tabp
feature section above replaces the skills-only framing with the fuller-plugin shape.
**Update (MAR-85):** the tabp-upgrade epic's core capabilities — `tabp settings.json`,
`.tabp/` workspace state, `/tabp:usage`, resumable runs, and the reflection/
self-verification (always-on verifier) engineering-rigor pattern — are **now shipped**
(verified on disk: `plugins/tabp/README.md`, `plugins/tabp/agents/*`,
`plugins/tabp/helpers/tabp_helper.py`, `plugins/tabp/schemas/*`); the tabp feature
section above records them as Must-have (shipped). Only the rich-Claude-artifact
rendering, the explicit recruiter-sign-off UX, and Claude Cowork-runtime verification
of the shipped shape remain unbuilt — these carry forward as tabp Should-have items
and are the scope of the tabp-upgrade epic's remaining follow-on work.

**Reversal note (MAR-42):** this amendment reverses the prior Vision guardrail that the
human owns "the merge button" — i.e. that `/acs:merge-pr` is invocable only by a human. Per
MAR-42 (design approved; **ADR-0028** — "merge-pr is agent/model-invocable; readiness gate +
branch protection are the merge brakes"), `/acs:merge-pr` is now agent/model-invocable. The
human still owns **requirement decisions**. The safety guarantee shifts from "a human must
press merge" to "merge happens only when the readiness gate (CI/approvals/conflicts/
protections) and the repo's branch protection pass, by whoever invokes; failures are
report-only; every attempt is audited," with agent-invoked merges additionally requiring an
approved review (m6). `/acs:ship` still deliberately stops at create-pr (review separation, not
a merge prohibition). This is a product-level Vision change only; the detailed `/acs:merge-pr`
behavior lives in `docs/requirements/functional/skills.md` and the skill prose and is delivered by MAR-42.

**Reversal note (MAR-2):** this amendment reverses the prior "non-Claude-Code runtimes
for the acs pipeline" product decision previously stated as an acs Won't-have. Per
MAR-2 (user-approved, C-1), **OpenAI Codex CLI is now a supported acs pipeline
runtime**. acs remains authored and distributed as a Claude plugin and the **one GMS
Marketplace product** — this adds a **second execution runtime for the pipeline**, not
a second product and not a per-runtime fork of the pipeline. Claude Code stays the
primary/today-shipping runtime; Codex CLI is a Could-have whose **MECHANISM** (mapping
the PreToolUse/SessionEnd hook gating, the per-skill reflection-subagent
protocol, and skill/agent dispatch onto Codex CLI) is **deferred to a dedicated future
multi-runtime epic's design phase / an ADR** — exactly as this PRD defers tabp's and
the Notion/remote-docs mechanisms. MAR-2 reversed **only the runtime clause**; the
GitLab/Bitbucket non-GitHub-forge Won't-have is **separately reversed by MAR-71** —
see the Reversal note (MAR-71) below.

**Reversal note (MAR-71):** this amendment reverses the prior "non-GitHub forges
(GitLab/Bitbucket)" acs Won't-have. Per MAR-71, **GitLab/Bitbucket become a Could-have**
— the delivery pipeline's tracker import/sync and PR flow extend to the additional
forges, with a **tentative version home at v0.7.0** (see roadmap M6 — v0.7.0; see the
acs Could-have "Non-GitHub forges (GitLab/Bitbucket) support" above). The **MECHANISM**
(forge API/auth mapping, MR-vs-PR semantics) is **deferred to the forge epic's design
phase**, mirroring the Notion/multi-runtime deferrals. This reversal does **not** reopen
any other Won't-have: Notion-only remote providers, ATS integrations, and the
wholesale-restructure guardrail all remain out of scope, unchanged.

Non-GitHub org-policy backends are out of scope — org enforcement targets the GitHub
org-controlled surface first (org rulesets / org-required workflows); other forges remain
Won't-have, consistent with the acs Won't-have above. Automatic org-wide migration or bulk
retrofitting of existing repos to an org policy is out of scope — applying org policy to a
repo is an opt-in/rollout action surfaced per repo, never an automatic mass rewrite (same
additive, no-wholesale-restructure discipline as C-2 above and the MAR-16..24 reset note
above). A general non-GitHub policy distribution system is out of scope.

Lowering a run's rigor after it has started — the system never silently reduces
rigor, and since ADR-0095 there is no mechanism that reduces it at all. This
entry used to bar *automatic* downgrade of a user-confirmed complexity tier
while admitting a **user-confirmed** mid-flight de-escalation (G25/C-12); both
the tier and that de-escalation path are retired. The delivery path is judged
once, from the plan, and `record_delivery_path` refuses to move a ticket
already on one — so the guarantee now holds by construction rather than by
convention.

A hosted / multi-tenant acs server operated as a running service for shared team
delivery state is out of scope — team-shared state (G23) and org-distributed defaults
(G24) stay config + shared-filesystem/tracker conventions, not a new backend service
the org must run and operate.

**Reversal note (MAR-97) — tabp retired; external consumer product introduced:**
this amendment **retires the tabp feature**. tabp was built and run as a **team
demo** of talent screening; it is no longer used, and its CV-screening
capability is **superseded by an external commercial consumer product** (an
agentic hiring SaaS, GMS-internal today with future external sale — not named
in this PRD; the name lands in a later amendment at launch) that acs delivers
as a consumer repo (see **G30**, **C-16**). Consequences of this retirement,
recorded across this PRD:

- The **tabp feature section** collapses to a retired stub (what tabp was, why
  retired, superseded-by, git-history pointer) — see Features above.
- The **tabp success metrics (T1-T7)** are frozen — retitled RETIRED, kept in
  place (not renumbered, not deleted) as a historical record.
- The **TABP recruiter / hiring team persona** is removed from Target users &
  personas (see the retirement note beneath that table).
- The **tabp feature constraint** and the runtime constraint's tabp clause are
  marked historical.
- The Marketplace's active catalog is now **1 plugin (acs)**; the **G20**
  catalog-growth/quality-bar goal is unchanged in intent and metric-corrected
  (no longer counting tabp as a passing catalog plugin) — it remains the path
  by which future plugins, including a possible reintroduction of a
  screening-adjacent capability, would join the catalog.
- **Physical removal — done (2026-09-16).** The MAR-97 amendment itself changed
  only `docs/product/prd.md` and `docs/product/roadmap.md`; the follow-up ticket
  it recommended has since deleted `plugins/tabp/**`, the tabp behavioural eval
  subtree, `tests/tabp/`, the tabp `marketplace.json` entry,
  `docs/requirements/functional/tabp.md` and the two tabp LLD flow docs, and
  stripped tabp from the HLD/LLD architecture docs. ADRs 0023-0027 stay,
  re-statused **Superseded**.
- **MAR-94 / PR #182 re-scope flag — resolved.** MAR-94 (PR #182) landed
  **acs-only** (merged as `62b4c99`, "Amend PRD: full evaluation coverage for
  plugins"): its acs-behavioral eval-coverage half shipped as **G31/G32/C-17**
  (above); the tabp eval-coverage half it originally proposed — tabp trigger +
  namespace evals under the reserved goal/target **T8** — was **mooted by this
  retirement** and never built; **T8** stays frozen/historical alongside T1-T7
  (Feature: tabp, above). No further re-scope action is pending.

**External consumer product — scope clarity:** the external commercial
consumer product referenced by **G30** is an **external product delivered
using acs**, not a marketplace plugin and not a catalog entry. acs treats it as
a **consumer repo, like any other** — its codebase never lives in this repo,
and acs runs the **same gated pipeline** against it with **no
consumer-specific pipeline fork** (see **C-16**; mirrors the "one pipeline, not
a parallel workflow" discipline used for tracker-first delivery, C-5). This
repo's own dogfooding and that consumer's delivery are two separate consumer
repos running the same pipeline, not two products.

**Platform-strategy direction — now split between in-scope and still-out-of-scope:**
the platform-strategy direction flagged by the prior (MAR-97) amendment as a
candidate future amendment is **now partially activated** by this amendment:

- **NOW IN scope (this amendment):** the **headless runner** (see **G34**, the
  Headless unattended runner feature, and the **C-18** safety invariant);
  **persona-lane segmentation**, delivered as the **AI-native operating model**
  (the five-seat personas extension + **G35** role accountability, above); and
  **vertical frontends**, recorded as **guidance** rather than a committed
  feature — see the vertical-frontend ladder immediately below.
- **STILL OUT of scope:** GMS-internal **MCP connector infrastructure** —
  recorded as a context note only, not designed here (see immediately below);
  the **desktop-app / coding-SaaS / per-department-bespoke-stacks** direction,
  now explicit **Won't-haves** (Features, above); and concrete hiring/titles
  beyond what the operating model states as decision rights (**C-19**).

**Vertical-frontend ladder (guidance, not a committed feature):** if/when a
vertical (non-CLI) frontend for acs is warranted, the climb is: (1) **Desktop /
Cowork chat** surface first: (2) a **thin read/trigger web portal** next; (3)
**embed in an existing system of record** (e.g. the tracker or a docs tool)
after that; (4) a **standalone app** only as a last resort. Each rung is
climbed only on **observed adoption signals**, never speculatively; no rung of
this ladder is a committed deliverable of this amendment.

**MCP connector infrastructure (context note, not designed here):** a
GMS-internal MCP connector layer was part of the platform-strategy direction
this amendment activates in part. It remains **out of scope / context-only**:
this amendment does not goal, feature, or roadmap MCP connector infrastructure;
it is recorded here so a future amendment has the context without re-deriving
it.

**External-consumer-product PRD pointer:** the external consumer product's own
PRD and roadmap live in **its own repo**, authored via the same greenfield
`/acs:create-prd` chain acs uses for any consumer repo — never in this PRD, and
the external consumer product is **never named** here (see the MAR-97
confidentiality rule, above). The retired tabp feature's **T1-T7** quality
themes migrate conceptually to that product's own PRD, where its
CV-screening-adjacent capability is now delivered — this PRD carries T1-T7 only
as the frozen historical record (Feature: tabp, above); it does not restate
them there.
