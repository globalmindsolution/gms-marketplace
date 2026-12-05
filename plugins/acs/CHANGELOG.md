# Changelog

All notable changes to the `acs` plugin are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Releases are automated: run **`/acs:release <version>`** to perform the five
steps below in one command — bump `version` to the same value in all FOUR
locations `.acs/settings.json` lists (`.claude-plugin/marketplace.json`,
`plugins/acs/.claude-plugin/plugin.json`,
`plugins/acs/.devin-plugin/plugin.json` and `.devin-plugin/plugin.json`),
point the `plugins/acs` entry's `ref` in `.devin-plugin/plugin.json`'s
`requiredPlugins` at `v<version>` — the marketplace entry's source is the
relative string `"./plugins/acs"` and carries no `ref` of its own — add a
matching section here, and merge to `main` — the Release workflow tags
`v<version>` and publishes a GitHub release using that section as the notes.

## [Unreleased]

### Added

- **`/acs:brainstorm` — explore ideas before the PRD** (ADR-0152). One read-only ideator per lens
  (users, solutions, technical, risks, or the lenses you name) diverges in parallel; you pick the
  shortlist in one grouped question; an author writes an unversioned brief at
  `<prd_dir>/brainstorms/<slug>.md` — each shortlisted idea's who, problem, value hypothesis,
  riskiest assumption and cheapest test, plus proposals toward the PRD — and a reviewer judges it
  beside the new `brainstorm_check.py` floor. Ticketless; the brief stays uncommitted for
  `/acs:create-pr`.

### Changed

- **`/acs:create-prd` reads brainstorm briefs on its own** (ADR-0152): its surveyor drafts a feature
  line for each shortlisted idea the PRD lacks and asks before carrying it in; nothing from a brief
  reaches the PRD without your recorded answer, and nobody edits a brief.
- Eight skill descriptions lost a mechanics clause (e.g. "left uncommitted for /acs:create-pr") to
  keep the listing under ADR-0151's budget with the new skill; the bodies still say it.

## [0.7.1] - 2026-12-05

### Changed

- **The release gate's paid routing run is five runs a case, not ten** (ADR-0150). At ten runs,
  about 2,900 sessions, a gate run hit a subscription's five-hour usage limit partway through and
  every later session failed, so it spent its budget and returned no verdict. Five runs is about
  1,450 sessions (~$110); the 9/10 per-skill and 99/100 suite thresholds are unchanged.

### Fixed

- **`/acs:setup`, `/acs:ship` and `/acs:update` are routed to again** (ADR-0151). Claude Code
  lists skills to the model under a character budget and lists the ones past it by name only. At
  about 24,400 characters acs's descriptions spent most of it, so the last four skills in the
  list — `set-doc-status`, `setup`, `ship`, `update` — reached the model with no description, and
  a request like "add the CI coverage gate" or "which acs version am I on" routed nowhere. Every
  description is now its trigger clause (about 16,100 characters in all), and a unit test keeps
  the listing under 17,000.
  The first gate run on the short text found four trigger phrases the cut had taken with it —
  "fix the review's blocking findings" (`/acs:code`), "targeted tests only", the request, query and
  message shapes `/acs:create-api-contract` designs, and the threat model's trust boundaries
  (`/acs:audit-security`) — and they are back.
- **`/acs:merge-pr --pr` lands ticketless and release PRs again.** It refused every PR carrying
  the `ACS` label as ticket-backed before checking `acs-exempt`, so a ticketless PR from
  `/acs:create-pr` (labelled `ACS` and `acs-exempt`) and an `/acs:release` PR (`ACS` on
  `release/*`) could not land through the exempt path. A PR is now ticket-backed when its
  branch embeds a ticket id, or when it carries `ACS` with neither exemption.
- **`/acs:create-e2e-tests` names a next step that exists.** It pointed to
  `/acs:run-e2e-tests --for-ticket <id>`, a flag that was retired, and said `ship.yaml` relays an
  e2e failure back to `/acs:code`. The next step is `/acs:run-e2e-tests <id>`; a red suite ends
  that step `failed`, which stops the run, and is filed as a regression ticket.
- **Plan approval has one documented owner.** The `/acs:create-impl-plan` references said both
  that a human approves the plan and that the standard and complex `/acs:code` legs run
  `plan-approval.py` at their Start. `/acs:code`'s pre-hook refuses those paths before any leg
  starts, so a human approves with `acs.py plan check` before running `/acs:code`. The
  plan-revocation steps now keep the superseded plan at `steps/create-impl-plan/iter-<n>/plan.md`
  instead of the retired `steps/code/plan-superseded-<k>.md`, and `/acs:code` no longer mentions
  a `--plan` argument it does not have.

## [0.7.0] - 2026-11-06

### Added

- **`/acs:manage-roadmap`: the roadmap is its own skill** (ADR-0145, #609). It writes and amends
  `roadmap.md` from the PRD's features. Each milestone's delivery status is derived from the
  tickets linked to it (`acs.py roadmap status`), never asserted. `/acs:create-prd` no longer
  writes the roadmap.
- **PRD templates** (ADR-0147, #611). The PRD hub and each feature PRD are written from the
  built-in `prd-default` and `prd-feature-default`. A repo's `.acs/templates/<name>.md`
  replaces either one, and its `## ` headings are the sections the authors must fill.
- **`/acs:setup` scaffolds the document templates** into `.acs/templates/` (ADR-0148, #612).
  `templates.lock.json` records which built-in each copy came from. A re-run refreshes a copy
  nobody edited, never overwrites an edited one, and reports a copy whose built-in has since
  changed as drift.

### Changed

- **The PRD is a hub plus one PRD per feature, written by parallel authors** (ADR-0142, #607).
- **Product tickets are made from the PRD and link to it; technical tasks may be unlinked**
  (ADR-0144, #608).
- **A feature PRD's `implemented` status is derived from its tickets** (ADR-0146, #610).
- **A PR with no ticket says so in its description** (ADR-0143). The convention check accepts
  `Ticket: none — <reason>`.
- **Narrow requests now reach their skills** (#621). `/acs:audit-security` routes a scoped ask
  (injection only, secrets only, vulnerable dependencies only, one directory). `/acs:code`
  routes "make the change" or "red-green-refactor" on any platform. `/acs:docs-sync` routes a
  doc fix folded into a ticket's branch before its PR is opened.

### Fixed

- **acs reaches GitHub through `gh api` REST only, so it works in a Claude Code session**
  (ADR-0149, #620). gh's porcelain commands (`gh pr`, `gh issue`, `gh label`, `gh repo view`,
  `gh release list`) run on GraphQL, which a Claude Code session refuses with HTTP 403.
  `/acs:release` stopped at its open-PR probe, and merge-pr readiness, create-pr metadata,
  create-ticket sync and import, and `/acs:update` had the same problem.
  - `acs_lib.gh_rest` now builds every call.
  - Projects v2 (`gh project …`) has no REST equivalent, so it stays the one GraphQL
    exception and remains non-critical.
  - `tests/acs/test_gh_rest_only.py` fails CI if a porcelain command is added back.
- **The handoff no longer fights the Stop hook** (#619). A handed-off step is marked, so
  neither the sender nor the receiver is forced to finish it, and the next invocation clears
  the mark.
- **Handoff receive and change snapshots work inside the Claude Code sandbox** (#616, #618).
  The device-node dotfiles the sandbox mounts are ignored, both by the snapshot and by the
  clean-tree check.
- **`/acs:create-pr` stops before pushing when a GitHub call fails**, and under `/acs:ship` it
  counts a commit approval given in the request (#616, #617).
- Four skills were clarified where paid evals showed them misread: handoff, create-test-docs,
  audit-design and create-architecture (#618).

### Evals

- 116 of 120 behaviour cases now have a recorded baseline (#614, #615, #617, #618, #619), and
  several graders the paid runs showed were wrong were fixed (#613, #618).

## [0.6.2] - 2026-10-09

### Changed

- **`/acs:create-pr` ships work in any git state, in a shorter skill that keeps the standards.**
  `acs.py pr plan-commits` now reports `ahead` (commits past the default branch) and `pushed`
  (origin has the branch at HEAD), and `pr commit` with no groups cuts the branch at HEAD for
  work committed on the default branch or a detached HEAD. The push is skipped when already
  pushed and the PR body lists every commit on the branch. `SKILL.md` goes from over 600 to
  about 190 lines: the goal, the mandatory commands and CLIs, and the rules that protect the
  user's history, with the lifecycle skeleton, clarification ledger, result document, post-hook
  and completion report kept (ADR-0141).
- **create-pr no longer prescribes one GitHub transport.** `gh repo view` and `gh pr …` use
  GraphQL, which a Claude Code session refuses (HTTP 403), so the skill stopped at its first
  critical call. It now names the operations and uses whatever access works (preferring
  `gh api` REST, or the session's GitHub tools), tries one other route on a critical failure,
  then stops. ADR-0141 relaxes ADR-0088 for create-pr only; `gh_failure_hint` knows the
  GraphQL refusal.

### Added

- A rule that any change to a skill keeps the acs standards and adds or updates its evals in
  the same change (`plugins/acs/docs/AUTHORING.md`, `CLAUDE.md`, the evals README), a new
  behaviour case `create-pr-committed-on-main`, and a refreshed `create-pr-gh-unavailable`.

## [0.6.1] - 2026-10-09

### Fixed

- **The marketplace is no longer released.** `marketplace.json` drops its
  `version`, and the `acs` entry becomes a `git-subdir` source on the
  `acs-stable` branch, which the Release workflow moves to each `v<version>`
  tag. Consumers update the plugin alone (`claude plugin update
  acs@gms-marketplace`); the release trigger is `plugin.json`, and the cut bumps
  three manifests instead of four. Per-marketplace pinning
  (`marketplace add …@v<x>`) no longer applies.

## [0.6.0] - 2026-10-08

### Added

- **`/acs:create-data-design`** (ADR-0126): a ticket-scoped Design skill that writes
  a ticket's data low-level design under `lld/<feature>/data/` — the logical ERD
  (entities, attributes, keys, cardinalities, database-agnostic) and the physical
  schema (tables or collections, types, indexes, constraints and a migration
  *outline*), both Mermaid `erDiagram`, for the enabled `design.lld_types` only.
  Documents only, never migration code; one designer writes both documents, a gap
  analyst per survey area runs beside the survey when `data/` already holds
  documents, and a reviewer judges in three slices beside the $0 checks. Owns
  `create-data-design-designer`, `-gap-analyst` and `-reviewer`.
- **`/acs:create-flows`** (ADR-0126): a ticket-scoped Design skill that writes a
  ticket's behaviour low-level design under `lld/<feature>/flows/` — one file per
  flow (sequence, and activity where it branches on business rules) and one per
  entity state machine — and, when enabled, `components/`. The writers run in
  parallel, one per flow group plus `write-states` and `write-components`, with an
  integration pass only when a slice reports a seam. Documents only; owns
  `create-flows-designer`, `-gap-analyst` and `-reviewer`. Both skills sit in
  `PLANNING_SKILLS` beside `/acs:create-design`, version every file through
  `acs.py design … --feature`, and take no run position. Neither branches,
  commits or opens a PR: the documents stay as local uncommitted changes, every
  path listed in the result's `states.files` for you to review and commit. 28
  skills (19 hooked), 33 agent files, eleven write → judge loops.

- **`acs.py job start|wait|status|stop`** (ADR-0125): a deterministic command
  (a build, a lint, a test suite) runs detached under the run's `jobs/` directory,
  started in the same turn as the subagents it runs beside; `job wait` is one
  blocking call that returns when every named job has ended (exit 0 all passed, 1
  one failed or stopped, 3 timed out still running — call it again, never `sleep`).
- **`parallel.max_agents`** (ADR-0125): the most subagents a skill spawns in one
  message, default 4, an integer from 1 to 16; beyond it, waves of that size.

- **Design versions and design ↔ code gap detection** (ADR-0122). Every HLD/LLD
  document carries version front matter (`status`: proposed → approved →
  implemented, or deprecated; `version`; `tickets`; `feature` on LLD documents), set
  only through the new `acs.py design check|init|bump|status`, which refuses an
  illegal transition. `/acs:create-architecture` runs a new
  `create-architecture-gap-analyst` beside its survey: every gap between the existing
  HLD and the code is classified unimplemented, undocumented or drifted, cited on both
  sides, and handled — documented as built, marked planned, or asked about — before
  the review passes.
- **`/acs:audit-design`** (ADR-0122): a read-only audit of the architecture set (or
  one feature) against the code, reading each gap against the document's status, with
  an offer to ticket what it finds.
- **An Audit phase, and `/acs:audit-security`** (ADR-0123). Read-only skills that
  run without a ticket, at any time, and write a report now form their own phase,
  Audit, beside Design, Build, Test and Ship: `/acs:audit-design` moves there, and
  the new `/acs:audit-security` joins it. It audits four categories, one
  `audit-security-auditor` each in parallel — `code` (OWASP Top 10 weakness classes
  with their CWE, one auditor per code area), `secrets-config` (hard-coded
  credentials, insecure configuration, CI that exposes secrets), `dependencies`
  (only through the scanners the repo already has installed — acs installs none and
  never names a CVE from memory) and `threat-model` (the code against
  `hld/data-flow.md` and `hld/cross-cutting.md`, when the architecture set has
  them) — then hands every candidate to one fresh-context
  `audit-security-adjudicator` that tries to refute it and defaults to refuted. The
  report ranks the confirmed findings `critical` → `low`, each with CWE,
  `file:line`, evidence, exploit scenario, fix guidance and `resolved_when`; an
  unexamined category is reported as uncovered, never clean, and a secret's value
  appears nowhere. It files no ticket and emits no SARIF. New role `auditor`
  (survey); 27 skills (18 hooked), 29 agent files. Set its models under
  `models.audit-security.auditor` / `.adjudicator`.
- **Audit reports follow a template** (ADR-0123): `templates/audit-design-report.md`
  and `templates/audit-security-report.md`, replaceable per repo with a copy in
  `.acs/templates/`. The template is the contract — its `## ` sections, in order,
  and the sections marked `acs:count <key>`, whose `### ` entries are counted. The
  post-hook refuses a completed audit whose report breaks it, and `states.audit`'s
  counts are derived from the report, overwriting what the result document claimed.
- **`/acs:setup` asks which design documents to write** (ADR-0120). A new
  `design` settings block — `hld_types` and `lld_types`, each a list from a fixed
  catalog (C4 views, conceptual ERD, API landscape, deployment, project structure,
  data-flow and capability maps; API contracts, logical and physical ERDs,
  sequence, activity and state diagrams, component and class detail) — is chosen
  with two multi-select questions. Defaults write nothing. The Design skills will
  read it; nothing does yet.
- **Tickets carry `features`** (ADR-0120): the slugs of the PRD features a ticket
  traces to. `/acs:create-ticket` proposes them, `/acs:analyze-requirements`
  confirms them, `new-ticket.py --features` sets them on a minted child, and the
  index records them.
- **`/acs:setup` writes `.claude/launch.json`**, the Claude Code Desktop app's
  preview-server config (Code tab and Browser pane). `setup detect` reports the
  file and guesses a dev server from `package.json` (npm, pnpm, yarn or bun), a
  Django `manage.py` or `bin/rails`; `setup apply` takes a `launch` answer,
  validates it against the documented schema, merges by configuration name
  (an existing entry is never replaced), warns about secret-looking `env` names,
  and refuses to rewrite a file that has comments.
- **Skills take requirements from any container** (ADR-0128). A ticket id,
  documents — in the repo, or attached from outside it (PDFs, images, markdown) —
  and a prompt are only containers of requirements, and one invocation may mix
  them: `/acs:analyze-requirements SHOP-12 ~/Downloads/spec.pdf "also bulk export"`
  keeps all three (it used to keep only the ticket). Every run now writes
  `subject/sources.json` (kind, ref, sha256, run copy), copies documents from
  outside the repo into the run (`<run>/subject/`, hashed; nothing is added to the
  repo) and generates `<run>/requirements.md` — the ticket's title, description and
  acceptance criteria numbered `AC-1…`, the prompt verbatim, the documents, and a
  `## Refined` section. New `acs.py requirements show|add|refine`; the step-start
  context carries a `requirements` block for every run; `run.json`'s subject gains
  an optional `sources` list. **No skill requires a ticket**: a ticketless run keeps
  its clarification ledger at `runs/<run-id>/clarifications.json`, the analysis loop
  is keyed by run, `/acs:create-design` reads `needs_design` from the requirements,
  `/acs:create-data-design` and `/acs:create-flows` take a feature slug, a prompt
  or documents, and `/acs:ship "<prompt>"` runs from its first step.
- **`/acs:analyze-requirements` works in Discovery** (ADR-0128, ADR-0129). Run on
  its own with no ticket — a PRD feature, a prompt, an attached specification — it
  writes the feature's living analysis to `<prd_dir>/features/<feature>/analysis.md`
  (versioned front matter plus `feature`), choosing the feature from the PRD's slugs
  in its one grouped ask. A later run on that feature — a ticket, or `/acs:ship` —
  starts from it, and the Design skills read it.
- **`/acs:set-doc-status`** (ADR-0130): a new unhooked Utility skill that approves,
  or otherwise moves the status of, the versioned Discovery and Design documents —
  the PRD, the roadmap, each feature's living analysis, the HLD and each feature's
  living LLD. It lists them by phase and feature, picks whole features, design
  areas or single documents in one grouped ask, offers only the legal targets
  (`approved` first for a proposed document) and a reason (required for
  `deprecated`), confirms, and runs one `acs.py design status --set`. Arguments skip the asks
  (`/acs:set-doc-status approved wishlist`). It commits nothing: it lists the
  changed files and points at `/acs:create-pr`. 29 skills.
- **The PRD and roadmap are versioned** (ADR-0130). `prd.md` and `roadmap.md` carry
  the design documents' version front matter: `/acs:create-prd` inits a new one
  `proposed`, bumps a changed one and checks both in its $0 floor; its author's
  byte-for-byte rule and its reviewer exempt the block, and a changed document must
  show a bumped version. `/acs:code`'s implementer bumps either when it reconciles
  a factual claim in it.
- **`acs.py design status` records the approver and is all or nothing**
  (ADR-0130). `--by NAME` (default `git config user.name <user.email>`) and
  `--reason TEXT` write `status_by`, `status_at` and `status_reason` beside the
  status; every document is validated before any is written, so a refused move
  leaves all of them as they were (doc 1 used to be written before doc 2 was
  refused).
- **`acs.py design list [--phase P] [--feature F]`** (ADR-0130): the versioned
  Discovery and Design documents grouped by phase and feature, each with its
  `status`, `version`, `problems` and the `allowed` targets from its status; a
  run's design-record folders (`lld/<feature>/<id>/`) are not listed.
- **Ticket handoff between team members, across machines** (ADR-0131).
  `/acs:handoff <ID>` sends a ticket in mid-flight to a teammate: one grouped
  ask for the note (done, in flight, next, decisions), each outside-repo
  attachment (include or skip — nothing outside the repo leaves unconfirmed)
  and the push, then `acs.py handoff send` packages the ticket's resume set —
  the uncommitted work, the ticket and its clarification ledger, the run ledger
  and baseline, each step's state, result, current artifacts and verdict, the
  trees the state cites, a manifest; absolute paths travel as tokens — as one commit on
  the run's base, built through a temporary index, and pushes it to the hidden
  ref `refs/acs/handoff/<ID>`. Audit trails, jobs, agents, locks, sessions and
  logs stay behind; `--dry-run` shows the package without pushing. The sender
  keeps everything. `/acs:handoff receive <ID>`
  (`acs.py handoff receive`) refuses a dirty tree, checks the work applies with
  `git apply --3way` in a temporary index before applying it, restores the run with local paths, raises the counters,
  deletes the ref (`--keep-ref` keeps it) and prints the command to continue;
  `/acs:handoff list` shows what is waiting. `--replace` re-sends over an
  existing ref, or receives over an existing local run after backing it up.
  The snapshot commit is the one commit outside `/acs:create-pr` — never on a
  branch, never merged (amends ADR-0127). Anyone with read access to the
  remote can fetch the ref.
- **Share run documents or keep them local, asked once** (ADR-0132). A run's
  own documents — a Development `analysis.md`, `plan.md`, `test-cases.md`,
  `design.md`, `api-contract.md` — are either shared (published to the phase
  folder and committed by `/acs:create-pr`, as before) or kept local (left in
  the run's step folder in the gitignored workspace: later steps read them
  through `acs.py artifacts show`, `/acs:handoff` carries them, and they never
  reach the repo or the commit plan). The first skill that writes one asks, in
  its one grouped ask, whether to share or keep local and whether to save that
  for you (`.acs/settings.local.json`) or for the team (`.acs/settings.json`);
  the new setting `docs.share_run_documents` records it, later runs follow it
  silently and name it in their report, and `/acs:setup` shows and changes it.
  The PRD, roadmap, HLD, LLD and a feature's living analysis are always shared.
  A headless run with no saved choice keeps its documents local for that run
  and saves nothing.
- **acs asks before creating a docs folder** (ADR-0132). When a phase folder
  resolves only to acs's built-in default — no `docs.*_dir` setting and no
  existing folder found — the first skill that would write there asks: use the
  proposed folder, give another repo-relative path (saved as `docs.<kind>_dir`
  in `.acs/settings.json`), or keep documents local. The living documents'
  first write into a missing folder (`/acs:create-prd`, a Discovery analysis,
  `/acs:create-architecture`, `/acs:create-data-design`, `/acs:create-flows`)
  asks the location only.
- **`acs.py docs where|decide`** (ADR-0132). `docs where --doc <name>
  [--run R]` (`analysis.md`, `plan.md`, `test-cases.md`, `design.md`,
  `api-contract.md`, `living:prd`, `living:architecture`) prints where the
  document goes, the saved share choice, the folder's resolution source
  (`setting`, `discovered`, `default`), the questions still owed (`needs`) and
  the proposed folder; `docs decide [--share yes|no --scope user|team]
  [--location KIND=PATH]… [--doc <name>] [--run R]` merges the answers into the
  settings file of that scope, creating it when absent and touching no other
  key (a "for me" answer's `.acs/settings.local.json` is kept out of git), and
  prints what it wrote and the new `where`. A publish
  into the repo while an answer is owed (`analysis publish` and every other run
  document write) exits 2 naming `acs.py docs decide`.

- **`/acs:setup` offers acs's Claude Code permission rules.** One more question:
  add `permissions.allow` rules for acs's own scripts (`Bash(python3
  *acs/*hooks/scripts/*.py*)`) and read-only git (`status`, `diff`, `log`,
  `rev-parse`, `ls-files`, `show`, `check-ignore`) to `.claude/settings.json`
  (team), to the main checkout's `.claude/settings.local.json` (me — ignored if
  nothing ignores it yet), or skip, which is the default. Nothing that writes is
  pre-approved. Setup also ignores `.claude/worktrees/`, where Claude Code puts the
  worktrees it creates. **Migration:** none — re-run `/acs:setup` to opt in.

- **`/acs:breakdown-ticket`** (ADR-0138): a new Utility skill that breaks an
  epic, or a story or task too large for one PR, into PR-sized children. It
  reads the ticket's requirements, the feature analysis, the tech design and,
  when there is one, the plan's oversize-split signal; proposes every child —
  title, type (`story`, `task` or `bug`), acceptance criteria, `features`
  inherited from the parent unless narrowed, `needs_design: false` and a size —
  in one grouped confirmation; then mints them with `new-ticket.py --parent`,
  saves their acceptance criteria and syncs them to the tracker through
  create-ticket's tracker-sync reference. A story or task being split becomes an
  epic that keeps its id. It warns, without blocking, when the epic's tech
  design is not `approved`. It runs inline, with no subagent. 30 skills.
- **`bug` is a ticket type** (ADR-0138). `/acs:create-ticket` files a defect as a
  `bug`, `new-ticket.py --type bug` mints one, and `templates/bug-default.md`
  describes it. A bug carries five optional fields — `severity` (`critical`,
  `high`, `medium` or `low`, separate from `priority`), `reproduction`,
  `expected`, `actual` and `environment` — and an acceptance criterion that a
  regression test reproduces it and passes after the fix. It syncs to a GitHub
  Project's `Bug` type option (a Project without one gets the usual "option
  missing" finding). A bug runs like a story: `/acs:analyze-requirements`
  reproduces it first, recording the reproduction or an open question saying it
  could not, and `/acs:create-impl-plan` makes a failing reproduction test,
  named for the bug, the first test of the first slice.
- **A child ticket inherits its parent's `features`** (ADR-0138).
  `new-ticket.py --parent` copies them unless `--features` is given.
- **Tickets link their documents** (ADR-0140). Every ticket has a
  `## References` section listing every document the repo holds for its
  features, found from the standard layout with no selection step: the PRD
  feature section (with its heading anchor), the feature's living analysis,
  `hld/overview.md` and the HLD views that name the feature, the living LLD
  (`api`, `data`, `flows`, `components`), the tech design and API contract of
  the ticket and of its parent epic, and the ticket's development `analysis/`,
  `plan.md` and `test-cases.md`. Each link points at the document on the
  remote default branch (`https://<host>/<owner>/<repo>/blob/<default>/<path>`;
  GitLab and Bitbucket URL forms too), so it is clickable in the tracker and
  never 404s; a document not on `origin/<default>` yet is listed as *pending*,
  with its path and no link. All four ticket templates carry the section, with
  `<!-- acs:references -->` markers that code fills. `/acs:create-ticket` hands
  the list to its type author, shows it in the confirmation and stores it;
  `/acs:breakdown-ticket` stores each child's and now writes each child's
  `tracker-body.md` before the sync, which a child was missing; `tracker sync`
  puts the block in every new issue. Skills read the same list from the
  step-start `context.references` and `requirements.md`'s new
  `## References`, instead of searching the repo. It is derived at read time,
  so tickets created before this change get it too. **Migration:** none.
- **`acs.py ticket references`** (ADR-0140): `(--ticket ID | --features a,b
  [--parent ID]) [--fetch] [--write] [--render]` prints the list with
  `default_branch`, `web_base` (`null` with `web_base_reason: "no-web-remote"`
  on a host acs cannot link to) and `remote_checked`; `--write` stores
  `references` on the ticket (a new optional `ticket.json` field), `--render`
  adds the markdown block as `block`.
- **`acs.py tracker refresh (--ticket ID | --pending) [--dry-run]`**
  (ADR-0140): recomputes a synced ticket's references and, when the rendered
  block changed, rewrites only the `## References` marker block of its GitHub
  issue (`gh issue view`, then `gh issue edit --body-file`); a ticket on the
  `local` tracker is stored and skipped. `--pending` covers every open synced
  ticket that still lists a pending document;
  `/acs:merge-pr` runs it after a merge, best-effort. A failure is
  non-critical (ADR-0088): one finding, never a stop.
- **`record-external.py --url`** (ADR-0140) keeps the issue URL a sync returns
  as `external.url`.

### Changed

- **⚠️ BREAKING: only `/acs:create-pr` branches, commits and pushes** (ADR-0127).
  Every other skill now leaves its output as uncommitted changes in the working
  tree, on whatever branch is checked out, and records every path it wrote in its
  result's `states.files` — `/acs:analyze-requirements`' publish, the plan, the API
  contract, the test cases, `/acs:code`'s implementers, `/acs:docs-sync` and
  `/acs:create-e2e-tests` no longer commit, and parallel writers no longer meet
  `index.lock`. `/acs:create-pr` turns the changeset into small reviewable commits —
  the ticket's documents, the design documents, per plan slice its tests then its
  code, the doc updates, the e2e suites — from the new `acs.py pr plan-commits`,
  shows them as a preview you confirm (or edit), and commits them with `acs.py pr
  commit` by pathspec before it pushes; changed files no step recorded are left out
  and listed, and files already dirty when the run began are never swept in. Every
  change, docs or code, goes through it, and it takes a ticket id or a prompt: with
  no argument it continues this checkout's current run, and with a prompt and no
  current run it groups every uncommitted change by layer (documents by doc set,
  then tests, then code); the review brake applies only when the run has a code
  step. `/acs:create-prd` and `/acs:create-architecture`
  no longer mint a delivery ticket, cut a branch, commit or open a PR: they run
  ticketless, like the audits, and leave their documents for `/acs:create-pr "<prompt>"`
  (`--allocate` is `/acs:create-ticket`'s alone, `DELIVERY_TICKET_SKILLS` is empty,
  and the shared `create-prd/references/delivery-pr.md` is deleted). A run records
  `baseline.json` at its first `acs.py step start`; the new `acs.py changes
  snapshot|diff` read the working-tree changeset in place of `git diff
  <default>...HEAD`, and the verdict's `reviewed_sha` now holds the snapshot tree the
  review judged. `/acs:release`'s `release/*` PR and `/acs:merge-pr`'s merge and
  cleanup are unchanged. **Migration:** after updating, expect your working tree to
  carry the pipeline's output until `/acs:create-pr` — do not commit it by hand
  mid-run, or the commit plan has nothing left to group. Run two tickets at once in
  a separate worktree each: one checkout has one working tree, so one changeset. A
  ticket in flight across the update keeps the commits its earlier steps made; its
  next step records a baseline and only later changes are grouped. Deliver a PRD or
  architecture change with `/acs:create-pr "<what changed>"` and land it with
  `/acs:merge-pr --pr <n>` (a PR with no ticket is labelled `acs-exempt`); stop
  resuming product-level runs by a delivery-ticket id — re-run the skill, which
  resumes this checkout's interrupted run. A script that read `states.pr` from `create-prd`/`create-architecture`, or
  the `commits` of `/acs:code`, reads `states.files` instead.

- **Skills run more in parallel** (ADR-0125). Every multi-agent skill caps a fan-out
  at `settings.parallel.max_agents` instead of a literal four (`code-small` keeps 2,
  `code-trivial` 1; `/acs:review-code`'s five lenses are one message).
  `/acs:review-code` starts its gate — build and lint as separate jobs, the unit suite
  with coverage as one — beside the lenses, waits for it only when adjudication leaves
  nothing blocking, and stops it otherwise; the suite still runs once per iteration.
  `/acs:create-impl-plan` runs the repo's existing suite once per run as a job beside
  the planner, read by the `tests` plan-review slice. The $0 draft checks of
  `/acs:create-test-docs`, `/acs:create-api-contract` and `/acs:analyze-requirements`
  (now in `analysis record-draft`, folded into `record-review`; `analysis publish` no
  longer runs them) and `/acs:create-e2e-tests`' TC-id coverage grep run beside the
  judge, failing that iteration. `/acs:create-prd`'s review is two reviewer slices
  plus a deterministic floor the coordinator runs itself. `/acs:create-architecture`
  writes the HLD in up to four file-group slices with an integration pass only on a
  reported seam (amends ADR-0121). `/acs:create-api-contract` skips iteration 2+'s
  integration pass when no seam moved. `/acs:audit-design` runs `design check` beside
  its gap analysts, and `/acs:create-pr` batches its independent `git`/`gh` calls.

- **One `tests` block** (ADR-0117): `tests.coverage` replaces `test_coverage_percent`,
  `tests.unit` the CI-gate `tests.command`/`setup`, and `tests.e2e` / `tests.<name>`
  replace `e2e` and `suites`. `per_iteration` is gone. **Breaking:** an old-shape
  file is refused by every skill until `acs.py settings migrate --write` rewrites it
  (`/acs:update` runs this step).
- **Jira is removed** (ADR-0117): `tracker.provider` is `local` or `github`;
  `tracker.jira`, `acli` and Jira sync are gone, and a `jira` provider migrates to
  `local`.

- **Models are set per skill and role** (ADR-0115): `settings.models.<skill>.<role>`
  is `{model, effort}`, both optional, scaffolded in full by
  `acs.py settings scaffold --write` and inheriting where absent. `acs step start`
  writes `.claude/agents/acs-<skill>-<role>.md` copies for the entries that set a
  value and reports the names to spawn in `context.agents`; the SubagentStart and
  SubagentStop hooks now match `^acs[:-]`. Replaces the `planner` / `executor` /
  `verifier` tiers, `models.overrides` and `context.models` (**breaking**: an old
  `models` block is rejected; run the scaffold).
- **`formats` and `enforcement` are removed** (ADR-0116). Branch, commit and PR-title
  style are the model's to follow; what a script must parse is fixed in
  `acs_lib.conventions` (branch `<type>/<ticket_id>-<slug>`, the CI exemptions, the
  `ACS` label, template names). The CI ticket-link check stays. Removed with them:
  the local `commit-msg`/`pre-push` hooks and `install-hooks.sh`, the
  `/acs:install-hooks` skill, `stacked-base.py`, `pr-conventions.py render-title`
  and `tracker.milestone` (a ticket's own `milestone` stays). **Breaking** for a repo
  that set a custom format; a leftover block is accepted and ignored.
- **`hook_gates` is removed.** A run with no evidence that the gates fired always
  warns; a gate that fired and refused still stops the step.
- The retired `enforcement.checks.pr_title`, `pr_description`, `acs_label` and
  `enforcement.pr_description_sections` are no longer declared in the schema
  (they are still accepted and ignored).

- **ADRs live under `docs/architecture/adr/`** (ADR-0119). When a repo has no ADR
  folder, `/acs:create-design` and `/acs:docs-sync` create it there instead of
  `docs/adr/`; an existing ADR folder is still found where it is, so nothing in a
  consumer repo moves.

- **⚠️ BREAKING: `/acs:create-architecture` writes the high-level design only**
  (ADR-0121). It writes `hld/overview.md`, `hld/tech-stack.md` and the new
  `hld/cross-cutting.md`, plus one file per enabled `design.hld_types` entry —
  including the new `hld/integration-map.md` (the API landscape), on by default —
  and nothing under `lld/`. One write architect replaces the write slices and the
  integration pass; the reviewer drops `hld-lld-consistency` (ten dimensions); the
  flow-list question is gone. **Migration:** existing `lld/flows/` and
  `lld/contracts.md` stay where they are and `/acs:docs-sync` keeps them current;
  the next re-run adds `cross-cutting.md` and `integration-map.md`. Turn types off
  in `design.hld_types` (`/acs:setup`).
- **`/acs:audit-design` runs without a ticket and writes its report from a
  template** (ADR-0123). It is not a workflow step, so no pre-hook opened a run for
  it and a first audit in a fresh checkout stopped at "no current run"; `acs step
  start` now opens a run over the invocation (or resumes this checkout's interrupted
  audit) and the post-hook concludes it. Its `report.md` follows
  `templates/audit-design-report.md`, and the gap counts in `states.audit` are
  counted from the report.
- **⚠️ BREAKING: ticket documents are no longer written to `docs/tickets/`; a
  run's documents live one folder per phase** (ADR-0128, superseding ADR-0090's
  in-repo ticket docs tree). A ticket now lives only in the workspace and your
  tracker — no `docs/tickets/<ID>/ticket.md` is rendered — and a run's documents
  are filed under its PRD feature: Discovery `<prd_dir>/features/<feature>/analysis.md`
  (the feature's living analysis); Design `<architecture_dir>/lld/<feature>/<id>/`
  (`design.md`, `api-contract.md`); Development `docs/development/<feature>/<id>/`
  (a Development run's `analysis.md`, `plan.md`, `test-cases.md`), where `<id>` is
  the ticket id, else the run id. `acs.py artifacts show` resolves by run
  (`--run`, or `--ticket` as before) and reports the phase folders;
  `acs.py artifacts migrate` is retired (it reports and writes nothing). The
  file-map guard now also denies an executor the run's Development and Design
  folders, as it did `docs/tickets/`.
  **Migration:** nothing to run — existing `docs/tickets/<ID>/` folders stay
  readable: every reader falls back to them when a phase folder has no such file,
  so tickets in flight keep their documents. Look for new tickets' documents in
  the phase folders, and for a ticket's fields in `acs.py ticket show` or the
  tracker rather than a `ticket.md`. To consolidate, `git mv` an old folder's
  `plan.md`, `test-cases.md` and `analysis.md` to
  `docs/development/<feature>/<ID>/` and its `design.md` and `api-contract.md` to
  `lld/<feature>/<ID>/`; its `ticket.md` can then be deleted.
- **The skills regroup into Discovery, Design, Development, Audit and Utility**
  (ADR-0129, amending ADR-0118). Discovery is `/acs:create-prd` and
  `/acs:analyze-requirements`; Design is `/acs:create-architecture`,
  `/acs:create-api-contract`, `/acs:create-data-design`, `/acs:create-flows` and
  `/acs:create-design`; Development is `/acs:ship` and its steps plus
  `/acs:merge-pr`; Utility is `/acs:setup`, `/acs:update`, `/acs:release`,
  `/acs:handoff` and `/acs:create-ticket` — a ticket is cut when the work needs one,
  not as a phase. The README's skill tables follow; no skill, gate or step changes.
- **An analysis is a folder, split by bounded context** (ADR-0133, amending
  ADR-0114 and ADR-0128). `/acs:analyze-requirements` no longer writes one long
  `analysis.md`: it always writes an `analysis/` folder — even for a change
  that touches one context — in the same places (Discovery
  `<prd_dir>/features/<feature>/analysis/`, Development
  `<development_dir>/<feature>/<id>/analysis/`, kept local
  `steps/analyze-requirements/local/analysis/`). Its `README.md`, which the
  forge renders when the folder is opened, holds the scope and summary, the
  refined acceptance criteria, the cross-cutting risks and decisions, the
  questions and assumptions, the verdict and a table of contexts; beside it,
  one plain-words kebab-case file per bounded context (`order-checkout.md`)
  holds that context's impact map with `file:line` citations, rules and edge
  cases, risks, open questions and API notes. `analysis record-draft` checks
  the folder — README's front matter, headings in order and table links, each
  context file's `context` key and headings, kebab-case names, no `index.md`;
  `analysis publish` copies every file, removes context files the new analysis
  dropped (inside the folder only) and records each file's sha. The skills
  that read an analysis read its README first and then only the contexts they
  need. `acs.py artifacts show` keeps `artifacts["analysis.md"]` (now the
  README) and adds `analysis_files`; `acs.py design list` shows a feature's
  analysis as one group of files, and `/acs:create-pr` commits the folder as
  one documents group. **Migration:** nothing to run — an `analysis.md`
  published earlier is still read, and the next analysis of that feature or
  ticket starts from it and writes the folder beside it. A script that parsed
  the single file reads `analysis_files` instead.
- **Shorter skills, same behaviour.** `/acs:analyze-requirements`,
  `/acs:create-api-contract` and `/acs:create-impl-plan` keep the steps every run
  takes in their `SKILL.md` and move the procedures a run reads only in some
  arms — templates, parallelism and messaging rules, the unreachable-user arm,
  the reviewer and publish details — into `references/*.md`, each behind a
  one-line pointer saying when to read it. The analyst agent reads the analysis
  templates from the skill instead of carrying a copy. A new test holds every
  `SKILL.md` to 400 lines and every agent to 200, with the files still over
  named at a ceiling they may not grow past. **Migration:** none.
- **⚠️ BREAKING: `/acs:create-api-contract` is a Design skill and writes
  documents only** (ADR-0134). It leaves `workflows/ship.yaml` — eight steps
  remain, and `/acs:ship` no longer runs it — and joins `/acs:create-data-design`
  and `/acs:create-flows` in Design: it takes a ticket (an epic included), a
  feature slug, documents or a prompt, needs no plan, and traces every item to
  an acceptance criterion rather than to a plan item. It owns the `api-contract`
  LLD type (disabled in `design.lld_types` → a recorded no-op) and writes the
  living `<architecture_dir>/lld/<feature>/api/<interface>.md`, one file per
  interface (a REST resource, a CLI command group, an event topic, a gRPC
  service), versioned through `acs.py design init|bump`, plus the per-run
  record `lld/<feature>/<id>/api-contract.md` that links each file at its
  version; the files are listed in `states.files` and `/acs:create-pr` commits
  them in its `design` layer. A new read-only `create-api-contract-gap-analyst`
  compares the feature's existing api documents with the code beside the
  survey (34 agent files). It no longer creates or edits OpenAPI, JSON Schema,
  proto or AsyncAPI files — `contracts_mode` and the `<contracts_dir>`
  detection are gone: `/acs:create-impl-plan` now reads the approved contract
  and plans the items that make those files, and `/acs:code` implements them.
  `/acs:analyze-requirements` no longer records `api_surface`; where an
  interface changes, its report's Next says to design it with
  `/acs:create-api-contract`. The plan's `owes` block is `test_cases` and `e2e`.
  **Migration:** run `/acs:create-api-contract <ticket | feature>` in Design,
  before `/acs:create-impl-plan`, for each change that adds or changes an
  interface — `/acs:ship` will not do it for you. Machine-readable contract
  files now change through `/acs:code`, from plan items; nothing edits them
  from the contract step. Old state keeps loading: an analysis carrying
  `api_surface:` still validates and the key is ignored, and a plan carrying
  `owes.api_contract` still loads with that key ignored. A run that already
  completed a `create-api-contract` step keeps the record; its cursor no
  longer asks for one.
- **⚠️ BREAKING: `/acs:create-design` is renamed `/acs:create-tech-design`, and
  its document is a versioned hand-off for team review** (ADR-0135). The old name
  is gone, with no alias. Its agents are `create-tech-design-designer` and
  `create-tech-design-reviewer` (role `reviewer`, was `design-reviewer`), its
  hooks `pre-`/`post-create-tech-design.py` and its gate
  `gate_create_tech_design` — the same `needs_design` brake, epics allowed. The
  document is `tech-design.md` in the run's Design folder
  `lld/<feature>/<id>/`, written in six sections: Decision & options, HLD views
  affected, LLD (API, Data, Flows and Components — snapshots of the feature's
  living `lld/<feature>/` documents, each linked at its version), NFRs, Risks and
  Open questions; a story marks the sections it does not need "n/a" with the
  reason. The reviewer also checks that flows, api and data documents agree with
  one another and that every snapshot links the document's current version. The
  document opens with `status: proposed` front matter written through
  `acs.py design init|bump`, `acs.py design list` now lists it from its per-run
  folder, and the skill ends by pointing at `/acs:set-doc-status approved
  <feature>`, then `/acs:create-impl-plan`, which states the document's status in
  its report and warns, without blocking, when it is not approved. The run
  artifact key stays `design` (`acs.py artifacts show design`; `tech-design` is
  an alias). **Migration:** invoke `/acs:create-tech-design` wherever you invoked
  `/acs:create-design`. A saved `models.create-design` block is migrated to
  `models.create-tech-design` automatically on load, its `design-reviewer` key
  becoming `reviewer` — nothing to edit. An existing `design.md`, and a run
  started under the old name (`steps/create-design/`), are still read wherever
  `tech-design.md` is looked for; a re-design writes `tech-design.md` beside it.
  Approve a design with `/acs:set-doc-status approved <feature>` — the reviewer's
  pass no longer stands in for the team's sign-off.

- **State files are written through `acs.py write`, never the Write tool**
  (ADR-0136), so a pipeline runs in a Claude Code worktree session. Such a
  session (`claude --worktree`, `EnterWorktree`, an isolated subagent) is
  refused the `Write` and `Edit` tools on any path in the main checkout, and
  the workspace is there — so a pipeline started in a worktree could not
  record a step. The workspace does not move: it stays at
  `<main-checkout>/.acs/state-machine`, one folder at the main checkout's root
  for every worktree. Now no skill or agent writes a state file with `Write`
  or `Edit`: the new `acs.py write <path> [--append] [--run R]` takes the
  content on stdin (through a quoted heredoc), writes it atomically, creates
  parent folders, prints `{"ok", "path", "bytes", "appended", "total_bytes"}`,
  and refuses with exit 2 any path outside the workspace root (`..` or a
  symlink) and the machine-owned ledgers that have their own verbs
  (`run.json`, `steps/<skill>/state.json`, `lock.json`, the indexes,
  `sessions/`, `filemap.json`). A relative path resolves against the run
  directory (`--run`, else the checkout's current run, which `acs.py context`
  now reports as `run_id`/`run_dir`). Survey and judge agents lose `Write`
  from their `tools:` allowlist; write roles still write repo files with
  `Write`/`Edit`. Under the Bash sandbox, `/acs:setup` now offers, with its
  permission rules, `sandbox.filesystem.allowWrite` for the workspace's
  absolute path, merged into the main checkout's `.claude/settings.local.json`
  (never the committed `.claude/settings.json`); `setup detect` reports it as
  `sandbox_rule`.
  **Migration:** none — no state moves and no stored path changes.

- **`/acs:docs-sync` keeps each feature's low-level design current, and moves a
  matching design to `implemented`** (ADR-0137). A new doc area, `lld`, owns
  `<architecture_dir>/lld/<feature>/{api,data,flows,components}/**` for the
  run's features (the requirements' `features`, else the ticket's); the
  `architecture` area keeps the HLD and the flat `lld/flows/`, and a run's
  record folder `lld/<feature>/<key>/` (`tech-design.md`, `api-contract.md`) is
  never edited. A new read-only agent, `docs-sync-gap-analyst`, runs one per
  feature beside the doc-updaters in iteration 1 and classifies every
  operation, entity, flow and component of the feature's documents `matches`,
  `unimplemented`, `undocumented` or `drifted`, with evidence, marking a
  document `implemented-candidate` when all of it matches (35 agent files). A
  `proposed` document is updated to match the code and bumped. Drift from an
  `approved` or `implemented` document is never rewritten silently: it is a
  question in docs-sync's one grouped ask — update the document (bumped, back
  to `proposed` for re-approval) or keep it and fix the code (a blocking finding
  for `/acs:code`); with no one to ask it is recorded as a blocking finding and
  `needs_input`. A `deprecated` document is left alone. After the review
  passes, each candidate moves `approved → implemented` in one
  `acs.py design status --set implemented --by acs` call, recorded with
  `status_by`, `status_at` and `status_reason` and listed in the result's
  `states.implemented` — which the post-hook derives from the documents' own
  front matter. A document with an element still unimplemented stays
  `approved`. The drift reviewer gains a seventh dimension, `lld-currency`, in
  its `placement` slice, and the scaffold gains `models.docs-sync.gap-analyst`.
  Nothing to migrate: a run whose ticket names no feature behaves as before.

- **⚠️ BREAKING: `/acs:create-ticket` drafts through a type author and a
  reviewer, and its `--fan-out` and `split` modes move to
  `/acs:breakdown-ticket`** (ADR-0138). The coordinator still parses the
  request, sizes it, asks every question in one grouped ask, confirms and
  materialises the ticket, but the draft is now written by one author for the
  chosen type — `create-ticket-epic-author`, `create-ticket-story-author`,
  `create-ticket-task-author` or `create-ticket-bug-author` — and checked by
  `create-ticket-reviewer` (concrete, testable acceptance criteria, the PRD
  trace and `features`, the type's own sections, an honest size, no invented
  facts) in at most two iterations before you see it. The rules every type
  shares live once, in `skills/create-ticket/references/authoring-rules.md`. An
  epic gets problem and outcome, scope, success metrics and a breakdown outline;
  a story its user value and Given/When/Then criteria; a task its technical
  outcome and a done-when checklist. 40 agent files; the scaffold gains
  `models.create-ticket.{epic-author,story-author,task-author,bug-author,reviewer}`.
  `/acs:create-ticket <epic-id> --fan-out` and `/acs:create-ticket split <id>`
  now refuse and name `/acs:breakdown-ticket`, and an epic's run ends with
  *Next: `/acs:create-tech-design <id>` (when `needs_design`) →
  `/acs:breakdown-ticket <id>`*. **Migration:** run
  `/acs:breakdown-ticket <epic-id>` where you ran
  `/acs:create-ticket <epic-id> --fan-out`, and `/acs:breakdown-ticket <id>`
  where you ran `/acs:create-ticket split <id>`; the oversize-split question in
  `/acs:create-impl-plan` now points there too. Existing tickets, partitions and
  tracker issues need nothing; the refusing flags go in the next release.
- **Shorter create-prd and create-ticket, same behaviour.** Both `SKILL.md` files
  are now under 400 lines. `/acs:create-prd` moves resuming, the spawn and
  fan-out rules, survey slices, the version front matter and the reviewer
  slices into `references/*.md`. `/acs:create-ticket` moves remote import,
  resuming, the headless confirmation arm and the detail of Steps 3-5 into
  `references/*.md`. Each moved block leaves a one-line pointer saying when to
  read it. The three corroboration grammars of create-prd's authoring notes now
  live in one `references/authoring-notes.md`, which the surveyor, author and
  reviewer read, so the surveyor and reviewer agents are shorter too.
  **Migration:** none.
- **⚠️ BREAKING: tickets carry no design flag; `/acs:create-tech-design` runs
  when you ask for it** (ADR-0139). `needs_design` is gone from `ticket.json`,
  the tickets index, `new-ticket.py`, `/acs:create-ticket` (no question, no
  confirmation, no recommendation from the epic author) and the children
  `/acs:breakdown-ticket` mints. `/acs:analyze-requirements` no longer judges
  whether a change needs a design: `needs_design_recommendation` leaves its
  `README.md` front matter (now `ticket` or `feature`, and
  `ready_for_planning`), and no design question is asked. A run's requirements
  carry no `needs_design`, so `context.requirements` and `acs.py requirements
  show` drop the key. `/acs:create-tech-design` admits any ticket — epic,
  story, task or bug — a prompt or documents; it refuses only an invocation with
  no requirements, or a ticket that is missing or archived. A design is found,
  not required: the step-start context's new `context.design = {exists, dir,
  source}` names the ticket's own `tech-design.md`, else its parent epic's, and
  `/acs:create-impl-plan`, `/acs:code`, `/acs:create-test-docs` and
  `/acs:review-code` read it when it exists and go on without it, silently,
  when it does not. An epic's run now ends *Next: `/acs:create-tech-design <id>`
  (when you want a design) → `/acs:breakdown-ticket <id>`*.
  **Migration:**
  - `new-ticket.py --needs-design` was removed and exits 2: drop the flag from
    any script that passes it.
  - `acs.py requirements refine` refuses a `needs_design` key, naming ADR-0139:
    drop it from the JSON you pass.
  - Old tickets, index entries, refined requirements and analyses are fine:
    one that still carries `needs_design` or `needs_design_recommendation`
    validates, and the key is ignored. Nothing to rewrite.
  - Run `/acs:create-tech-design <id>` (or with a prompt or documents) when you
    want a design; nothing asks for one any more, and nothing refuses one.

### Removed

- **⚠️ BREAKING: the session-handoff skill is gone; `/acs:handoff` is now a
  ticket handoff between members** (ADR-0131, superseding ADR-0003's
  "cross-machine handoff is out of scope"). `/acs:handoff` no longer flushes,
  finalizes and unlocks the current run for a fresh session on the same
  checkout — "hand off" / "continue this in a new session" no longer route to
  it. The context-pressure resume is **unchanged**: a step that runs low on
  context still pauses itself through `handoff.py` (`interrupted`,
  `stop_reason: context_pressure`, lock released, `continue_with` printed),
  and the `PreCompact` hook still writes `handoff-context.md`. A phase
  handoff needs no skill: approve the documents with `/acs:set-doc-status`,
  open the docs PR with `/acs:create-pr`, tell the next team.
  **Migration:** to stop a long session, just stop it (the `SessionEnd` hook
  releases the lock) and re-run the same skill or `/acs:ship <ID>` later — it
  resumes from the interrupted step as before. A script that ran
  `/acs:handoff` for a session handoff should call `handoff.py --summary …`
  directly, or drop the call. To pass a ticket to a teammate, push access to
  `origin` is needed for `refs/acs/handoff/*`: a ruleset that restricts ref
  creation outside `refs/heads/` must allow it.

- **⚠️ BREAKING: `/acs:create-docs` is removed (ADR-0124).** The quality,
  operations, principles and standards doc sets are no longer bootstrapped by
  acs. Its `create-docs-author` and `create-docs-reviewer` agents, the
  `pre-`/`post-create-docs.py` hooks, `templates/{quality,operations,principles,standards}/`,
  the `DOC_SETS` table and its fan-out helpers, the `acs.py fanout batches`
  command, `acs.py step start --doc-set` and the `doc_set` ticket field are
  gone, with its ten routing and seven behaviour eval cases and its tests.
  26 skills (hooked 18 → 17), 27 agent files. `citation_check.py` and
  `structure_lint.py` stay; the scheduling recipe `/acs:run-e2e-tests` points
  at moved to its own `references/test-scheduling.md`.
  **Migration:** write and maintain the principles, standards, quality and
  operations docs by hand — `/acs:create-design`, `/acs:create-impl-plan`,
  `/acs:review-code` and `/acs:docs-sync` find them where they are, as before.
  Merge any open create-docs delivery PR by hand (`gh pr merge`) —
  `/acs:merge-pr` no longer reads that skill's state. Run
  `acs.py settings migrate --write` to drop `models.create-docs` from
  `.acs/settings.json`. The ADR-0118 note below that says to write principles and
  standards with `/acs:create-docs` no longer applies: write them by hand.
- **⚠️ BREAKING: `/acs:project`, `create-project`, `standardize-project` and
  `/acs:create-requirements` are removed (ADR-0118).** Their skills, agents, hooks,
  eval cases and tests are gone, with the `project_mode` detector and the
  `auditor`, `scaffolder`, `build-checker` and `additive-checker` roles. 29 skills
  → 25 (hooked 19 → 16, unhooked 6 → 5, legs 6 → 4), 33 agent files → 25. The
  `models` settings for the three hooked skills go with them. This is the first
  step of the Discovery / Design / Development regrouping ADR-0118 sets out.
  **Migration:** merge or close any open scaffold, standardization or requirements
  PR by hand (`gh pr merge`) before upgrading — `/acs:merge-pr` no longer reads
  those skills' state — and drop their entries from `models` in
  `.acs/settings.json`. Scaffold a greenfield repo with `/acs:create-ticket
  "Scaffold the repository per the architecture docs"` and `/acs:ship`; install
  CI gates and the e2e templates with `/acs:setup`; write principles and
  standards with `/acs:create-docs`. An existing `requirements/` set stays
  readable context.

### Fixed

- **A worktree inside the checkout no longer leaks into a run's changeset.** A
  Claude Code worktree at `.claude/worktrees/<name>/` (or any embedded repository
  never committed as a submodule) appeared in the main checkout's snapshot as a
  gitlink: `acs changes diff` listed it, `/acs:create-pr` showed it as left out,
  and `/acs:handoff` packaged it, so the receiver got a bogus submodule entry. The
  snapshot now leaves such repositories out, `handoff receive` drops any gitlink a
  package carries, and an embedded repository with no commit no longer breaks the
  snapshot. **Migration:** none.
- **`/acs:setup`'s suggested pipeline names `/acs:breakdown-ticket`.** The
  pipeline in its next steps stopped at `/acs:create-tech-design`, so it skipped
  the step that mints an epic's children (ADR-0138). It now runs
  `/acs:create-tech-design` → `/acs:breakdown-ticket`, then the delivery steps.
  **Migration:** none.
- **Evidence sidecars are no longer treated as design documents.** A
  `<doc>.evidence.md` sidecar inside `lld/<feature>/` (the architect charter writes
  them) was listed by `acs.py design list` as a document with no front matter, and a
  bulk `acs.py design status` that named one (a shell glob over a folder does)
  refused the whole batch. The lister now leaves sidecars out, and `design status`
  reports each one `skipped` and moves the documents beside it. **Migration:** none.

## [0.5.0] - 2026-09-30

> ### ⚠️ v0.5.0 IS the implementation-pipeline redesign
>
> This section is APPEND-ONLY, so the entries below it are the cycle's own
> history and several of them describe surface that a later entry in the same
> cycle re-cut. **Where this block and an entry below disagree, this block is
> what ships.** Nothing it supersedes was ever released: v0.4.9 is the
> installed plugin, and the whole workflow layer, the eleven new skills and
> the ticket-keyed run ledger exist only on unreleased `main`. Cutting v0.5.0
> from mid-cycle `main` and applying the redesign afterwards would have
> published eleven skills' contracts and then re-cut every one of them weeks
> later — consumers migrating twice, the second time out of a surface that had
> existed for days. See `plugins/acs/docs/REDESIGN-IMPLEMENTATION-PIPELINE.md` §0.
>
> Superseded within this cycle, by the entries under **The v0.5.0 redesign**
> below: `workflows/ship.yaml` version 2 and its `delivery:` block; the
> per-step `paths:`, `when:`, `requires:`, `needs:`, `boundary:`, `on_fail:`,
> `on_replan:`, `exclusive:`, `id:`, `name:`, `stop_after:` and `max_parallel`
> keys; `workflows/phases.yaml` and its `internal:`/`aliases` maps;
> `acs.py path show | set`; `acs.py workflow next`; `acs.py start | finish |
> phase validate`; `skill-start.py` and `pipeline-step.py`; the verifier inside
> `/acs:code` and `agents/code-verifier.md`; `/acs:analyze-ticket` (renamed);
> the `/acs:test` alias (removed outright rather than deprecated for a
> release); ticket-keyed state partitions and the `phases/` artifact level; the
> `status: skipped` and `status: handed_off` step statuses; and the XML message
> contract.

### The v0.5.0 redesign

The pipeline had accumulated its decisions in the wrong places: a workflow
file that decided whether a skill applied, a state machine that mixed the run
with the step, and a `/acs:code` that planned, implemented and graded itself.
Each of those is re-cut here. Nine entries, one theme — **every decision moves
to the place that has the evidence for it**.

- **⚠️ BREAKING: `workflows/ship.yaml` is version 3, and it is a LIST.** A
  `version`, a flat list of skill names, and one optional `loops:` entry. The
  schema REJECTS `when`, `paths`, `requires`, `needs`, `max_parallel`,
  `exclusive`, `on_fail`, `boundary`, `delivery`, `id`, `name` and
  `stop_after`. The declared order IS the dependency order and every step runs
  on every run.

  `loops:` is the one construct that is not a step, and it is not a condition
  either — it tests nothing about the change, it declares that two steps form
  a cycle and how many times (`from: review-code`, `back_to: code`,
  `max_iterations: 3`, `on_exhausted: fail`). It cannot live inside a skill
  because it spans two of them.

  **Why no conditions:** a skill whose applicability is decided by a workflow
  predicate cannot be invoked by hand and trusted, because on its own it never
  evaluates the condition the workflow was evaluating for it. Every skill must
  work standalone — from a ticket id, a prompt or a document — so the decision
  has to live in the skill. **Migration:** a repo that overrode
  `.acs/workflows/ship.yaml` must port its override; the shipped file is the
  worked example and `acs.py workflow validate` names the offending line.

- **A step that owes nothing records an EVIDENCED no-op, and is never skipped
  by a predicate.** Its own pre-hook reads the plan's `## Contract` block and
  completes the step from it at no token cost, carrying the sentence that says
  why. **Silence is not permission to skip:** a step with no Contract entry to
  stand on runs and decides for itself. This is what replaced the `when:` /
  `paths:` / `requires:` predicates — the outcome is the same steps not
  spending tokens, but the reason is now recorded by the skill that owns it
  rather than asserted by a file that never saw the change.

- **⚠️ BREAKING: order is VALIDATED, not declared twice.** Each skill ships
  `skills/<name>/acs.yaml` — `phase`, `reads.required`, `reads.optional`,
  `writes` — and `acs.py workflow validate` checks that every step's required
  reads are written by an earlier step. Swap two steps whose order does not
  matter and it passes; swap two whose order does and it names the pair and
  the line. `workflows/phases.yaml`, `schemas/phases.schema.json` and
  `acs_lib/phases.py` are removed with the registry they were, along with the
  "only build/test/ship skills may be steps" rule. There is no central list of
  skills any more: adding a skill is adding a directory.

- **⚠️ BREAKING: two state machines, keyed by RUN.**
  `runs/<run-id>/run.json` is the run machine; `steps/<skill>/state.json` is
  the step machine. They are separate on purpose: that is what lets a skill
  the workflow never names — `/acs:create-design`, say — keep step state and
  take no position in any run. **The cursor is not stored, it is DERIVED:**
  the first step in workflow order that is not `completed`, so it can never
  disagree with the ledger it is read from.

  A step is `in_progress | completed | failed | interrupted`. `handed_off` was
  a reason wearing a state's clothes and `skipped` was a decision the workflow
  had no standing to make; both are retired. A `stop_reason` belongs to an
  `interrupted` step only and comes from a closed set of three —
  `session_end`, `needs_input`, `context_pressure`. A completed or failed
  step's narrative goes in `summary`. Step state records `invocations[]`, not
  `runs[]`: a RUN is the whole pass over the workflow, and a step is invoked
  within it.

  Five invariants are checkable on demand with `acs.py run check` — among them
  **I1** (at most one `in_progress` step per run) and **I5** (a `steps` entry
  the workflow does not name is refused). The run id is derived from the
  subject, so nobody has to remember one: ticket `MAR-590` runs as `MAR-590`,
  a prompt as its slug plus four hex characters, a second run on the same
  subject as `…-r2`. **Migration:** run-keyed partitions replace ticket-keyed
  ones and the `phases/` artifact level is gone; `migrate_workspace.py`'s
  preflight reads both the old flat `<skill>-state.json` and the new
  `steps/<skill>/state.json` layouts.

- **`acs.py run` and `acs.py step` — one CLI verb per machine.**
  `run new | show | next | check | abandon` drives the run;
  `step start | finish | show` drives the step; `result validate` checks a
  step's result document before the post-hook consumes it. They replace
  `acs start`, `acs finish`, `acs phase validate` and `acs workflow next`,
  and with them the `argparse` skill enums that were a fourth central list of
  the skills — `--step` validates against the resolved workflow instead.
  `acs.py workflow show | validate` stays. `acs.py plan path` reads the plan's
  `## Contract` block, so `/acs:code` reaches it through a CLI rather than the
  heredoc Python its SKILL.md used to carry (ADR 0001). `/acs:ship` is a thin
  loop over `acs.py run next` and nothing else.

- **⚠️ BREAKING: `/acs:review-code` — the review is a step, not a phase inside
  `/acs:code`.** An implementer that grades its own output ran the full unit
  suite inside an iteration that might be discarded, and gave per-finding
  adjudication to only one of the four delivery paths. The review is now its
  own step, and every path gets it:

  Five read-only lenses run in parallel over the changeset; each candidate
  finding then goes to ONE fresh-context adjudicator prompted to refute it, so
  the agent that judges a finding is never the agent that raised it; and a
  final gate runs the build, the lint, the full unit suite and coverage.
  **That gate is the only place the full suite runs** — `/acs:code` writes the
  tests its change touches and stops. Lens E blocks on the change's own
  documentation as well as its correctness. Blocking findings re-enter at
  `code` through the workflow's single loop for at most three rounds; a fourth
  FAILS the run rather than passing it with findings. Gone with the carve-out:
  the verifier inside `/acs:code`, `agents/code-verifier.md`, the legs'
  per-path verifier shape and iteration ceiling (review properties, so they
  left with the review), and the `post_code_test` settings block.

- **`/acs:create-impl-plan` works the way Claude Code's plan mode works.** It
  was a six-heading template — Scope, Approach, API/data changes, Test plan,
  Risks, Out of scope — and a template with a section per heading gets a
  section per heading whether or not that heading has content. The plan is now
  free-form prose written for a human to approve in ONE read, ending in one
  section of fixed shape:

  ```
  ## Contract
  delivery_path: standard
  owes:
    api_contract: true
    test_cases:   true
    e2e:          false
    reason: "CLI-only change; no HTTP surface, no browser flow"

  ### Executor tasks & file map
  - task 1: plugins/acs/hooks/scripts/acs_lib/run.py, tests/acs/test_run.py
  ```

  It is not a template and it is not a form: short is not empty, and a plan
  that says everything it needs to in four paragraphs is a good plan.
  `plan_sha256` hashes the whole file — prose and contract alike — so editing
  either invalidates the approval. `### Executor tasks & file map` keeps its
  exact heading because the file-map guard and `plan-approval.py` already key
  on it. The retired headings are actively refused, so the template cannot
  come back by habit.

- **⚠️ BREAKING: the delivery path is judged ONCE, by `/acs:create-impl-plan`,
  and recorded in the plan.** It is not a workflow key, not a separate CLI
  write and not re-judged mid-run: `acs.py path show | set` and `ship.yaml`'s
  `delivery:` block are both removed, and the plan's `## Contract` block is
  the single record. The plan is the first artifact that names the files, the
  tests and the surfaces, so it is the first place the judgement can rest on
  evidence rather than a guess. `/acs:code` reads it with `acs.py plan path`
  and dispatches to the matching leg; a plan that understates the work is
  caught at review and its remedy is a replan, which rewrites the Contract —
  never a raise that leaves two rigors inside one run.

- **⚠️ BREAKING: `/acs:analyze-ticket` is `/acs:analyze-requirements`, and
  `/acs:test` is removed outright.** The rename matches what the skill
  produces (`analysis.md` is a requirements analysis, and the skill takes a
  prompt or a document as readily as a ticket). The `test` alias that was to
  survive one release is removed with this one instead, because the surface it
  aliased was itself never released; `/acs:run-e2e-tests` is the skill, and no
  ledger key named `test` is accepted. **Migration:** update any script or
  prose that invokes either old name.

- **Every skill takes a ticket id, a prompt OR a document.** The subject is
  every skill's input, not a ticket id that some skills happen to accept. A
  run started from a prompt records the prompt; from a document, the path and
  its hash. This is the property the whole conditions-free workflow rests on:
  a skill that decides for itself, from inputs it resolves itself, is a skill
  that behaves the same whether `/acs:ship` reached it or a person typed it.

**Skill count: 32 → 32.** One added (`review-code`), one removed (the `test`
alias), one renamed. 32 agents, all reachable; 19 pre- and 19 post-hooks; 15
JSON schemas. This release is not a surface reduction — it is a re-cut of
where the decisions live, and the surface is the same size on the other side
of it.

**Kept deliberately**, named so a "from scratch" reading does not discard
them: the clarification ledger and its `--source assumption` discipline; the
lock protocol; gate evidence; derived verdicts; the file-map guard and its
denial records; cost, token and session attribution; the four delivery paths
and their `code-*` legs; plan approval bound to `plan_sha256` and written only
by `plan-approval.py`; and the split where the plugin owns the skills and the
consumer owns the pipeline.

**Two documented divergences from the redesign note**, so neither is silent:

1. `REDESIGN-IMPLEMENTATION-PIPELINE.md` §4.8 lists `acs artifacts migrate` as
   removed ("there is no migration"). It ships anyway. That command migrates
   the human-facing **ticket documents** into `docs/tickets/<ID>/` — a move a
   v0.4.9 consumer does have to make — while "no migration" is a statement
   about the **run ledger**, which is re-keyed and does not carry forward.
   Removing it would strand the documents without giving the ledger anything.
2. §3.10 (`/acs:create-pr` creates the branch, rather than
   `/acs:analyze-requirements`) is NOT landed. The redesign calls it "the
   riskiest mechanical change in the redesign", safe "only if step 4 is
   reliable", and names the §5 pre-push guard as the enforcement that makes it
   so. That guard does not exist: `hooks/hooks.json` carries `PreToolUse`
   matchers for `Skill` and `Write|Edit|MultiEdit|NotebookEdit` only, and
   nothing refuses a push of the base branch itself. Landing the branch move
   without it would mean committing to a checked-out `main` with no backstop.
   Branch creation therefore stays in `/acs:analyze-requirements`, exactly
   where v0.4.9 has it, until the guard exists.

**The record is reconciled with the re-cut** (follow-up). Every ADR whose
Decision rested on a carrier this cycle removed now carries an append-only
amendment naming what carries it instead, and ADR-0100 records the message
contract that replaced `acs-messages.xsd` — two contracts, not one: a
subagent's return is XML checked on the attributes the snapshot path needs
(`acs_lib.lifecycle.validate_message`), and the documents a step writes are
JSON validated by JSON Schema, one central envelope plus a
`skills/<name>/state.schema.json` fragment per skill.

- **`xmllint` is no longer part of the acs toolchain.** `/acs:setup`'s Step 0b
  preflight (`acs_lib.check_toolchain`) stops listing and offering it: with the
  XSD and `validate_xml.py` gone, nothing acs runs shells out to an XML tool.
  A consumer that installed it for acs can drop it; nothing else changes.

- **Fixed: the three pre-hook gates that had gone silent.** `/acs:merge-pr`
  and `/acs:create-design` exited 0 on every profile — a merge with no PR
  reference recorded anywhere was reachable, and so was a design for a ticket
  never flagged for one. Neither skill is a step of `ship.yaml` v3, and the
  gate returned before its brakes for any skill the resolved workflow does not
  name, so the rows had nowhere left to live. They live in
  `gates.SUBJECT_GATES` now: a third table beside `ARCHITECTURE_GATED` and
  `PRD_GATED`, consulted before the step check and therefore not switchable
  off by a workflow edit. The refusal wording is the one the goldens record,
  and the PR-reference lookup is re-expressed over run-keyed state — a
  completed step carrying `states.pr` on one of the ticket's runs — rather
  than the retired `flow: ticket|product` split.
  Ticket: MAR-586.

  **`acs gate --skill <name>` now answers what the hook answers.** It reported
  `{"ok": true}` for an epic `pre-code.py` refuses outright, because
  `mutate=False` left it with no run and every check sat past that return. It
  judges a run *projected* in memory instead (`run.projected_run`): the run
  the subject would open, computed and never written, so the query gained the
  hook's sight without gaining its writes — it still creates no run, takes no
  lock, opens no step and settles no no-op. Anything scripted on its exit code
  will see refusals it did not see before; they were always the hook's answer.
  See ADR-0101.

- **Fixed: a post hook no longer strands the step a mis-shaped PR reference
  lands on.** `states` is typed as a bare object, so `states.pr` can be any
  JSON value and a string or a list reached the post hook through the
  sanctioned write path. Reading it raised an `AttributeError` *after*
  `save_state` had already persisted the invocation, so the step was finalized
  and its lock never released — the ticket stayed locked, and the next
  session to reach a gate was refused as locked by another session. The value
  is now checked before it is read: the hook warns on stderr, records no PR
  number and finalizes the step normally.
  Nothing is swallowed — the pre-hook brake still refuses a mis-shaped
  reference by name and tells you which file to correct.


> ### ⚠️ The skills-independence refactor contains BREAKING changes
>
> Read this before updating:
>
> 1. **`/acs:ship` takes a ticket id, not a prompt.** `/acs:ship "Add wishlist support"` is refused; create the ticket first (`/acs:create-ticket "…"`, then `/acs:create-design <id>` when the ticket needs design) and run `/acs:ship <id>`.
> 2. **The human-facing ticket documents moved out of the workspace** into `docs/tickets/<ID>/`. Run **`acs.py artifacts migrate`** once per repo, or set `artifacts.tickets_path: null` in `.acs/settings.json` to keep everything in the workspace partition exactly as before.
> 3. **`/acs:code` no longer plans.** It requires a `plan.md` written by the new `/acs:create-impl-plan`; a ticket with no plan is refused with a pointer to it.
> 4. **`/acs:test` is renamed `/acs:run-e2e-tests`.** `/acs:test` survives as an alias for one release and is then removed.
> 5. **The `size`, `stakes` and `lane` ticket fields are gone, and `workflows/ship.yaml` is now version 2.** A v1 workflow file is refused with a migration pointer rather than adapted, because its single `code` step names a skill that no longer exists. Nothing on disk needs converting: a ticket minted by an older build that still carries the three fields is read as if it did not, and the rigor decision those fields fed is made instead by `/acs:ship` after `/acs:create-impl-plan`, from the plan, and recorded on `pipeline-state.json`. A repo that has **overridden** `.acs/workflows/ship.yaml` must port its override to v2 — add a `delivery:` block and give the `code` step a per-path `skill:` mapping (the shipped `workflows/ship.yaml` is the worked example). The retired helpers `derive_lane`, `verify_depth`, `escalate_lane`, `guard_axes`, `recommend_stakes`, `confirm_deescalation` and `record_escalation_event` are removed outright, along with `acs.py lane apply` / `lane deescalate` and the `settings.high_stakes_paths` glob list they read; `acs.py path show | set` replaces them. See ADR-0095.

### Added

- **An eval suite for `/acs:setup`** (`evals/setup/`, tag `setup`): eight
  `claude plugin eval` cases, six where setup should run and two where it
  should not. Each starts from a scripted Python repo and is scored against
  a no-plugin baseline on what setup wrote: the settings file, the ignore
  entries and the CI copies, plus the reply. Run it with
  `claude plugin eval . --tag setup --scaffold --allow-tools Bash Write Edit
  --judge-model sonnet`. The free graders are calibrated offline against ideal
  and bad runs; the suite has not been piloted end to end yet.

- **`release.version_locations` takes a bare path.** An entry may be just the
  repo-relative file, e.g. `".claude-plugin/marketplace.json"`, which means
  `{"file": <path>, "pointer": "/version"}` — where a manifest's version
  almost always sits. The object form is unchanged and still needed for any
  other pointer, and the two forms can be mixed. This repo's own release block
  now lists its four manifests that way.

- **One delivery path, judged once, from the plan** (ADR-0095). `workflows/ship.yaml` v2 declares a `delivery:` block — `classify_after` (the step after which the judgement is made; `create-impl-plan` in the shipped workflow) and `paths` (the vocabulary, cheapest first: `trivial`, `small`, `standard`, `complex`). After that step is satisfied, `/acs:ship` reads `plan.md`, judges the ticket onto ONE path using the rubric in `skills/code/references/classify.md`, and records `delivery_path` plus a one-sentence `delivery_path_reason` on `pipeline-state.json` via `acs.py path set`. Every later read takes the recorded value; the writer REFUSES to move a ticket already on a path, which is what keeps a resumed run from splitting one pipeline across two rigors.

- **Two new per-step keys, and per-path values for two existing ones.** A step may carry `paths: [...]` and is recorded `skipped` on any other path — exactly as a false `when` is, so it already satisfies a `needs` edge and the four paths reconverge without a single extra edge. `skill` and `boundary` may each be given as a mapping keyed by path instead of a scalar. In the shipped workflow that is what makes `trivial` skip `create-test-docs` and both e2e steps, and what gives only `standard` and `complex` the `full_verify_stop` boundary.

- **Four `/acs:code` legs**: `code-trivial`, `code-small`, `code-standard`, `code-complex`. `/acs:code` is now a ~130-line dispatcher that resolves the recorded path and calls the matching leg; each leg declares its own executor shape, verifier shape and iteration ceiling (2 on the cheap paths, 3 on the deep ones), and they share the protocol, execute and verify instructions under `skills/code/references/`. The legs own no agents and no hook scripts: each runs `skill-start.py --skill code`, so the partition, `code-state.json`, the ledger key and `post-code.py` are `code`'s throughout, and each spawns `acs:code-executor` / `acs:code-verifier`. They are internal legs in `workflows/phases.yaml`, nameable only through a per-path mapping.

- **`acs.py path show | set`** — read and write the judged path. `set` refuses an undeclared path, an empty reason, and any attempt to re-judge; `show` prints the recorded path and reason.

- **The verifier's dimension 16 is `Path audit`** (replacing `Approval-audit`). It reads `delivery_path` and `delivery_path_reason` fresh from `pipeline-state.json` and judges whether the changeset is the work that reason describes, weighing what it TOUCHES rather than how much. A contradiction is a blocking finding whose remedy is a REPLAN — the run ends `failed` with `stop_reason: plan_superseded` and `ship.yaml`'s `on_replan` edge returns to `/acs:create-impl-plan` — never a mid-run re-route.

- **The delivery pipeline's ORDER is declared in `workflows/ship.yaml`** — a data file, not prose and not hook code. `version`, `name`, `stop_after`, `max_parallel` and a list of `steps`, each with `id`, `skill`, `needs`, `when`/`requires` predicates, `args`, `boundary`, `on_fail`, `on_replan` and `exclusive`. A consumer replaces it wholesale with `<repo>/.acs/workflows/ship.yaml` (override, never a merge). `workflows/phases.yaml` is the companion registry that groups every skill into exactly one of five phases — design, build, test, ship, utility — and is the single source for the workflow schema's allowed-skill enum, the README skill table and `/acs:metrics` grouping. Both are parsed by `acs_lib/yamlsubset.py`, a strict, line-numbered, stdlib-only YAML subset (no pyyaml, per the plugin's no-dependency rule), and validated against `schemas/ship-workflow.schema.json` / `schemas/phases.schema.json`.

- **`acs.py workflow show | validate | next`** — the CLI over that file. `show` prints the resolved workflow and whether it came from the override or the plugin default; `validate [--file PATH]` exits 2 with `<path>:<line>: <reason>`; `next [--ticket ID]` walks the DAG against the ticket's `pipeline-state.json` ledger and prints the READY steps (`mode: single|parallel`, `ready`, `done`, `blocked_by`, `statuses`). `/acs:ship` is now a thin loop over `workflow next`: it invokes the ready step, or fans several ready steps out as parallel legs (one git worktree and one leg branch each, merged back in file order), until `stop_after`.

- **Five new hooked Build/Test skills** (20 hooked skills of 31 skill
  directories at this point in the release; 17 of 28 once the doc-set fold
  below lands): **`/acs:analyze-ticket`** (writes `analysis.md` — problem restated, impact map, recorded questions, assumptions, risks, refined acceptance criteria, and the `api_surface` verdict the pipeline branches on), **`/acs:create-impl-plan`** (`/acs:code`'s plan phase carved out whole — planner agent, spec fold, executor file map, plan approval, plan revocation — ending in an approved `plan.md`), **`/acs:create-api-contract`** (writes `api-contract.md` plus the machine-readable contract files under the new `contracts_path`, only when the analysis found an API surface change), **`/acs:create-test-docs`** (writes `test-cases.md`: `TC-n` cases typed unit/integration/e2e, every acceptance criterion traced by at least one case) and **`/acs:create-e2e-tests`** (writes the ticket's e2e suites from the e2e-typed rows of `test-cases.md`).

- **`acs.py artifacts migrate [--dry-run] | show [--ticket ID]`** — the one-shot, idempotent migration of every live partition's `ticket.json`, `design.md` and `phases/code/plan.md` into `docs/tickets/<ID>/`, leaving a `ticket.json.moved` pointer where `ticket.json` was; `show` reports where a ticket's documents currently resolve from. Archived partitions are not migrated.

- **Three settings keys**: `artifacts.tickets_path` (default `docs/tickets`; explicit `null` keeps every artifact in the workspace partition), `contracts_path` (default `docs/api`; `null` = the ticket folder only) and `workflow.advisories` (default `true`).

- **The file-map guard's denials are a durable audit trail** (MAR-578, #530).
  Every deny appends one event to `runs[-1].guard_events` on the executor's
  `<skill>-state.json` (`ts`, `skill`, `iteration`, `tool`, `target`,
  `reason` ∈ `outside_map|control_input|unreadable_payload`,
  `declared_count`), never on a fail-open branch and never able to change the
  verdict; `acs.py guard events --ticket <id> [--skill code]` prints them, and
  `/acs:code`'s result contract derives `states.review.guard_denials` from
  them.
- **The eval sandbox no longer hides acs from claude** (MAR-574, #525): the
  measurement harness's `HOME` override used to leave the plugin unregistered
  in every measured session, so routing probes scored misses that were the
  instrument's.
- **The paid eval suite reports only real failures** (MAR-575, #531): a run
  whose setup never reached the state its scenario declares is `unmeasured`
  and blocks on its own coverage axis, instead of counting as a plugin
  failure or vanishing.
- **The dogfood repo's per-ticket paid e2e gate is retired** (MAR-579, #529)
  in favour of the acs-evals tiers: `.acs/settings.json`'s release gate is
  `make -C evals eval-source`, `measure` and `perf`, and no ticket
  pays for a model run of its own.

### Changed

- **`/acs:analyze-requirements` runs on a controller, not on prose
  (ADR-0114).** A new `acs.py analysis` group owns the loop:
  `next` (read-only) prints exactly one action — `plan`, `survey`,
  `synthesize`, `clarify`, `draft`, `review`, `publish`, `completed`,
  `blocked` or `failed` — with every path it involves, and `plan --areas`,
  `record-survey`, `record-synthesis`, `record-clarify [--blocking-open]`,
  `record-draft`, `record-review`, `publish` and `record-publication` move it.
  State lives in `steps/analyze-requirements/loop.json`, written only by the
  controller and held to the new `schemas/analysis-loop.schema.json`. Every
  record verb reads the `<result>` snapshots and artifacts itself; none takes
  a verdict. `record-review` derives the pass from the three judge slices'
  `<finding>`s; a blocking set identical to the previous iteration's
  (dimension, file, normalised text, order-insensitive) ends the run
  `failed`/`stalled` instead of spending another draft pass; the cap stays 3.
  A missing or malformed snapshot, a wrong `skill`/`phase`/`iteration`/`slice`,
  a missing artifact or a `needs_input` result now **blocks** with the reason
  and spends no iteration. `publish` refuses unless the last review passed on
  the exact draft bytes, runs `front_matter_check` and `structure_lint`,
  copies the draft byte-for-byte, and commits ONLY the ticket's docs folder
  with `formats.commit_message`; it never pushes. The code-impact survey moved
  to a new agent, `acs:analyze-requirements-impact-analyst` (a `survey` role on
  the `executor` tier, one per declared code area); the analyst keeps a
  `requirements` lane, the synthesis and the draft. SKILL.md now says what
  each action means and no longer decides ordering, the pass rule or publish
  mechanics; its description is unchanged. 33 agent files, all reachable.

- **Every skill's documented modes are behaviour cases.** `evals/behaviour/`
  grew from 27 to 105 cases, 2–7 per skill. Each documented mode, branch and
  refusal now has a case: resuming after a handoff, the evidenced no-ops, the
  gates that must refuse (an edited plan, a failed review, an unflagged
  design, an epic), inputs that must stop for the user, and the four `code`
  legs' paths. Each case is calibrated for free, and none has run yet (same
  host limit as below). GitHub success paths are still not cases, since an
  eval run has no `gh`. The calibration check now reports a play that cannot
  run against its own case, rather than aborting every case after it.
- **Every skill has a behaviour case, graded against a recorded baseline**
  (ADR-0113).
  - **27 new cases under `evals/behaviour/`,** one per skill not covered by
    `setup/` or `artifacts/`. Each starts from a shared fixture repo seeded
    through the plugin's own CLIs, and grades what the skill did: the files
    it wrote, the state it recorded, the reply it gave. Skills that need
    GitHub are graded on their local effect and on reporting the `gh`
    failure as a finding.
  - **Every free grader is calibrated for free,** from each case's own
    `calibration.py`: an ideal play through the plugin's real writers passes
    them all, and every bad play fails at least one.
  - **`baseline` graders.** Every behaviour case states its criteria in
    `baseline.criteria.md`. `scripts/record_baseline.py` runs a case once,
    keeps the run only if every grader passed, and writes `baseline.jsonl`
    and the `baseline` grader together; a free check fails either one
    without the other.
  - **Not yet run.** Behaviour runs need a host where Claude Code's Bash
    sandbox starts; none has run or recorded a baseline.
  - **Migration:** none for consumers.

- **The routing evals follow the per-skill subagent refactor** (ADR-0109).
  - **The gate refuses a run that hit a usage or session limit,** whatever
    turn count the CLI reports. The first full gate run hit the account's
    session limit part-way: every `update` run and half of `ship`'s errored
    with `turns: 1`, and `scripts/eval_gate.py` scored them as misroutes. A
    negative or control would have read the same runs as passes. The only
    error a scored run may now carry is the turn limit.
  - **Prompts use the new role names:** the plan's implementers (was
    executors) and the changeset review (was the verifier).
  - **`review-code` leads its description with the requests it owns,** and
    `analyze-requirements` names them, after the refactor's rewrite of its
    description left it routing 27/30.
  - **Migration:** none for consumers.

- **The routing suite rate is 99/100** (ADR-0112, amends ADR-0111).
  - A three-run sweep routes 716 of 720 description runs (99.4%); every miss
    is the model looking at the repo before calling the right skill. A suite
    rate of 1.0 fails on one such look in ~2,400 runs, so it could never pass.
  - Each skill must still route 9/10 of its runs, and negatives and controls
    every run.
  - **Migration:** none for consumers.

- **The routing gate runs ten phrasings ten times, and every run must route**
  (ADR-0111, amends ADR-0107).
  - **Each of the 24 described skills has ten phrasings,** up from three. The
    suite grows from 90 to 258 routing cases.
  - **The paid step runs each case ten times** (`--runs 10 -j 8`). The cost
    ceiling rises from $40 to $250; a full gate run is about $190.
  - **Each skill must route at least 9/10 of its pooled runs, and the suite
    every run** (`--min-skill-rate 9/10 --min-suite-rate 1`). A single misroute
    in any description case fails the release.
  - **Migration:** none for consumers. The pre-push `acs-evals` hook keeps
    three runs at 2/3.
  - **Every described skill now tells the model to call it first.** A one-turn
    routing run failed whenever the model searched the repo (Glob, Grep, Read,
    ToolSearch for a shell) before invoking the skill, and `review-code` lost
    requests to Claude Code's built-in `code-review`. Each of the 24 described
    skills' descriptions now ends with "call it as your first action … it
    locates the context itself", and eight weak skills (`review-code`,
    `docs-sync`, `run-e2e-tests`, `code`, `create-api-contract`, `create-prd`,
    `install-hooks`, `create-docs`) name the requests they own. On one-run and
    three-run samples the suite went from about 80% to about 96%; negatives and
    controls still pass every run.
  - **Routing runs turn Claude Code's auto-memory off**
    (`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` on the gate command and in
    `scripts/eval_changed.py`). Some misses were the model listing the
    sandbox's always-empty memory directory with its one turn.

- **`/acs:analyze-requirements` runs in three stages: impact, clarify, store.**
  The skill now checks the codebase for impacts, makes the requirements clear
  with you, and stores the analysis in the ticket's docs folder for reuse.
  - **Impact.** The analyst's survey is its own pass
    (`<constraint name="pass">survey</constraint>`), separate from the draft:
    it derives the impact map from the code and writes only the authoring
    notes. When `docs/tickets/<id>/analysis.md` already exists, the survey
    starts from it — each impact row re-verified as still true / changed /
    gone, answered `C-n` entries carried forward, and a
    `## Changes since the last analysis` section in the notes. The notes end
    with `## Questions for the user` in four groups: open questions,
    conventional defaults to confirm ("Assumed: … — confirm or correct"),
    proposed refined acceptance criteria, and a needs_design recommendation.
    A survey sliced by repo area is now reconciled by a dedicated
    `slice="synthesis"` analyst pass (`iter-1/authoring-synthesis.md`, joined
    last with `acs.py notes merge`) BEFORE you are asked anything; the draft
    pass no longer writes `## Synthesis`.
  - **Clarify.** After the ledger check, every remaining question — defaults
    included — is asked in ONE grouped AskUserQuestion, with at most one
    follow-up round; anything still open after it makes the analysis
    `needs_input`. Confirmed refined criteria and a confirmed `needs_design`
    are written into the ticket with `acs.py ticket save`, so every later
    skill plans from the clarified ticket; rejected proposals are recorded
    and not applied. No questions → the stage is skipped and the report says
    so. **Behaviour change:** conventional defaults used to be recorded as
    assumptions without asking; that now happens only when no user is
    reachable (a non-interactive run with no relayed answers), where
    `ready_for_planning: true` is still kept.
  - **Store.** One draft pass writes the analysis from the notes and the
    answers (`## Questions` carries every `C-n` with its answer,
    `## Refined acceptance criteria` says what was confirmed into the ticket,
    `## Assumptions` only what went unanswered). The impact reviewer's
    `completeness` dimension now also fails a question for the user that was
    neither answered nor carried, and a confirmed criterion the ticket does
    not carry. The published analysis is the reusable record
    `/acs:create-impl-plan`, `/acs:create-api-contract`, `/acs:create-test-docs`
    and the next analysis read.
  - **Files.** Each analyst pass has its own report and snapshot:
    `iter-1/analyst-survey.json` (a slice: `analyst-<area>.json`),
    `iter-1/analyst-synthesis.json`, and the draft's `iter-<n>/analyst.json`;
    `survey` and `synthesis` are reserved slice ids. A resumed run works out
    which stage it reached from the survey notes, the ledger and the draft.
  - **Migration:** none. Front matter, the seven sections, the result
    `states`, the 3-iteration cap and the judge slices are unchanged.

- **Parallelism by default: sliced fan-out inside a skill, parallel groups in
  the workflow** (ADR-0110, amends ADR-0096 and ADR-0109).
  - **Coordinators fan out wherever the work splits.** A coordinator runs N
    instances of the SAME agent in one message, each over a disjoint slice,
    at most `max_parallel = 4` per phase (a skill with its own cap keeps it:
    `/acs:create-docs` stays at 2 for doc sets). Writers slice by default,
    from iteration 1, whenever the deliverable splits into disjoint files;
    judges slice at five or more check dimensions (two or three slices, each
    deterministic checker and each one-off run in exactly one of them);
    surveys slice when the scope spans two or more disjoint top-level repo
    areas, with every slice's open questions in one grouped ask. Each
    SKILL.md states its own partition rule.
  - **Slices are named on the message and in the files.** Tasks and results
    carry `slice="<id>"`; a slice writes `iter-<n>/<role>-<id>.json|.md` or
    `iter-<n>/authoring-<id>.md`, and the SubagentStop hook files its snapshot
    at `iter-<n>/<role>-<id>-message.xml`, so siblings never overwrite each
    other. A slice id is letters, digits, `_` and `-`; the hook refuses
    anything else.
  - **New: `acs.py notes merge --out <file> <slice files…>`** joins slices
    deterministically, by `## ` heading, into the one file every reader and
    checker expects (`authoring.md`, `<role>.md`). Slice ids are each input's
    stem minus the prefix the inputs share, so ids may contain hyphens. A
    missing slice fails the merge.
  - **Joining is not synthesizing.** After parallel writers, one more
    instance of the same writer role runs with `slice="integration"` before
    the judge (`/acs:code-complex`'s integration implementer, generalised): it
    reconciles only the seams the skill names — shared terms and IDs,
    cross-references, index and overview files, shared fixtures and config —
    records them in `iter-<n>/<role>-integration.json`, returns an unsettled
    conflict as `needs_input`, and is skipped when one writer ran. A single
    writer consuming merged survey slices records their contradictions under
    `## Synthesis`; the coordinator de-duplicates judge slices' findings.
  - **A sliced judge passes only when every slice passed** — completed, zero
    blocking findings. A failed or missing slice fails the iteration, and a
    resumed iteration re-runs only the slices whose report is missing.
  - **`ship.yaml` may declare a parallel group.** A step entry may be a list
    of two or more skill names; the shipped workflow runs
    `[create-e2e-tests, docs-sync]` as one, after `review-code` and before
    `run-e2e-tests`. `acs.py run next` adds `due` (every unfinished member of
    the cursor's stage) and `parallel`; invariant I1 now allows the members of
    ONE stage to be `in_progress` at once, and `acs step start` refuses a step
    only while a step of another stage is open. `/acs:ship` starts every
    member, advances their coordinators in lockstep in its own session, asks
    you once for all of them, and lets each finish itself. `acs workflow
    validate` also refuses a skill named twice and a loop end inside a group.
    The out-of-order advisory now names the cursor and stays silent for a
    member that is due.
  - **The file-map guard handles several live writers.** A write is judged
    against its own writer's map when the hook payload names the agent, else
    against the union of every live writer's scope — never against whichever
    writer started last.
  - **Migration:** none. A `ship.yaml` override without a group, and a skill
    that never slices, behave exactly as before. Parallel commits on one
    branch that meet git's `index.lock` wait and retry; the lock is never
    deleted.

- **⚠️ BREAKING: subagents follow each skill's logic, and a skill carries no
  manifest** (ADR-0109, amends ADR-0092, ADR-0096 and ADR-0101).
  - **Roles are named for the work.** The generic `acs:<skill>-executor` /
    `acs:<skill>-verifier` pair is gone. Each skill owns only the roles its
    logic needs: `create-prd` and `create-requirements` run a surveyor, an
    author and a reviewer; `create-impl-plan` a planner and a plan-reviewer;
    `standardize-project` an auditor, a scaffolder and an additive-checker;
    `code` (and its four legs) an implementer per file-map partition; and so
    on — `plugins/acs/docs/INTERNALS.md` "Subagents" has the table. Still 32
    agent files, all reachable.
  - **Each role has a kind** — `survey`, `write` or `judge`
    (`acs_lib.skills.ROLE_KINDS`). The kind picks the model tier
    (`settings.models` keeps its `planner` / `executor` / `verifier` keys:
    survey roles and create-impl-plan's planner run on `planner`, write roles
    on `executor`, judge roles on `verifier`) and arms the file-map guard
    while any `write` role runs.
  - **The phase is the role.** Tasks and results carry `phase="<role>"`; each
    agent's report is `steps/<skill>/iter-<n>/<role>.json` (`.md` for a
    judge), and the SubagentStop snapshot is `iter-<n>/<role>-message.xml`.
    `derive` still reads a pre-rename run's `execute*.json`.
  - **`create-ticket`, `create-pr` and `merge-pr` spawn no subagent.** Their
    coordinators run the steps inline from `references/materialize.md`,
    `publish.md` and `merge.md`.
  - **`skills/<name>/acs.yaml` and `schemas/acs-skill.schema.json` are
    removed.** Legs are `acs_lib.skills.SKILL_LEGS`. `acs workflow validate`
    checks only that each step is a shipped skill and not a leg, and that
    every loop goes back; the reads/writes order validation and the
    `warnings` it printed are gone. The pre-hook no longer refuses or warns
    because an upstream artifact is missing: each skill falls back to the
    run's subject (the ticket's acceptance criteria, the prompt or the
    document), so an out-of-order `ship.yaml` override validates and runs.

- **Nothing about the eval suite runs in CI** (ADR-0108, extends ADR-0022).
  - **The free eval checks moved out of CI discovery.** Case shape and coverage,
    grader calibration, the gate's own tests, and four probe-expectation classes
    that were buried in doc tests moved from `tests/acs/` to
    `tests/evals/check_*.py`. CI's `unittest discover -s tests` never loads that
    directory.
  - **No CI test reads the case files.** The strict case reader moved with the
    checks. Doc tests that pinned the routing-coverage count now derive it from
    the shipped skills.
  - **The checks run locally.** The new `acs-eval-checks` pre-commit hook fires
    when a commit touches the suite, a skill, the hook scripts, the schemas or
    the gate. CI's pre-commit job skips it. The release gate still runs the
    checks first.
  - **An `acs-evals` hook runs the changed skills' cases, locally, on the
    Claude subscription.** It runs on `git push`, or on demand with
    `pre-commit run acs-evals --hook-stage manual`. `scripts/eval_changed.py`
    diffs the branch against `origin/main` and runs only the changed skills'
    cases, three times each. It never runs the full suite; the release gate
    does.
    - It applies the release gate's rules to the touched skills: any
      negative/control misroute blocks, and so does a skill routing less than
      2/3 of its pooled runs, and so does a gated case that could not run.
      Explicit and behaviour cases are reported.
    - It is on by default (`git config acs.evals false` turns it off). Its
      budget is a $25 runaway guard on computed cost. It never runs in CI and
      never passes `--trust-plugin`.
  - **Migration:** none for consumers. Contributors run `pre-commit install`
    and `pre-commit install --hook-type pre-push` once per clone.

- **Routing is graded on the first move and gated by skill, not by prompt**
  (ADR-0107).
  - **The old gate could not pass.** It ran every routing case at the CLI's
    default per-case threshold of 1.0, including the `explicit` cases, which
    are not observable.
  - **A routing run is now one turn,** so a request misrouted to `/acs:ship`
    can no longer pass a step's case when `ship` invokes that step.
  - **Each skill a user reaches by description has three phrasings.** One of
    them, tagged `confusable`, borrows a neighbouring skill's words. There are
    three new requests answered in prose that must fire no skill. The suite
    grows from 39 to 90 routing cases.
  - **The gate runs the CLI with `--threshold 0 --json`, then
    `scripts/eval_gate.py`.**
    - Negatives and controls must pass every run.
    - Each skill must route at least 2/3 of its pooled runs, and the suite at
      least 9/10. Both rates are provisional until a baseline is taken.
    - A partial, stale or unreadable result fails the gate. So does a run that
      never reached the model.
  - **A new free test calibrates every setup and artifact grader.** It plays an
    ideal run and bad runs through the plugin's own writers. It found two
    graders that could not fail, and both are fixed: `create-ticket-artifacts`
    passed a run that only started the skill, and `resume-and-verify` passed on
    a comment mentioning `/health`.
  - **Migration:** none for consumers. The earlier routing numbers are history,
    not a baseline.

- **The CI convention check enforces one rule: the PR description names its
  ticket** (ADR-0106). `acs-conventions.yml` passes a PR whose description
  names the acs id (`<prefix>-<n>`), a `#<n>` issue reference, or an issue
  link. `acs-exempt` or an exempt branch still skips it. Branch name, title,
  description sections, the `ACS` label and commit subjects are no longer
  checked in CI; the optional local `pre-push` and `commit-msg` hooks still
  check branch names and commit subjects. `enforcement.checks.pr_title`,
  `checks.pr_description`, `checks.acs_label` and `pr_description_sections`
  are retired: accepted and ignored. `pr-conventions.py check` now verifies
  exactly what CI will, and its title, label, format and section flags are
  accepted and ignored. The workflow needs no git history and only
  `contents: read`. The job keeps the name `Branch / PR / commit conventions`,
  so branch protection that requires it keeps working. `/acs:create-pr`'s
  stacked-base pre-flight now stops the run only when `checks.commit_message`
  is on; otherwise its replay advice is a warning. The local `pre-push` hook
  reads only a new branch's own commits, where it used to walk the whole
  history and refuse every first push once `main` held plain squash subjects.
  Re-run `/acs:setup`, or re-copy the workflow and
  `.acs/ci/check-conventions.py`, to pick it up.

- **acs runs without `/acs:setup`, and the PR title carries no ticket id**
  (ADR-0105). `ticket_prefix` is optional and defaults to `ACS`, so tickets
  are `ACS-1`, `ACS-2`, …; a repo that wants its own prefix sets it by hand.
  No settings file is required: the "Run /acs:setup first" refusal is gone,
  and a malformed value such as a lowercase prefix is still refused. The first
  state write creates `.acs/state-machine/.gitignore` containing `*`, so the
  workspace stays out of `git status` whether or not setup ran. The default
  `formats.pr_title` is `{title}`: the PR description's Ticket section links
  the ticket, and branch names and commit messages still carry the id.
  `/acs:setup` no longer asks for a prefix or mentions `workspace_path`. The
  CI convention checker uses the same defaults and checks a repo with no
  settings file against them instead of failing. The plugin, the schema and
  the checker had drifted on the `pr_title` default, and a test now keeps the
  three level. Repos whose settings name a prefix or a `pr_title` keep them;
  re-copy `.acs/ci/check-conventions.py` from the template to pick up the new
  defaults.

- **`/acs:metrics` and `/acs:usage` are removed, and acs records no usage**
  (ADR-0104, superseding ADR-0082 and amending ADR-0103). Both skills go, with
  everything that existed only to feed them: `metrics_aggregate*.py`,
  `metrics_render*.py`, `usage_reader.py`, `acs_lib/metrics.py`
  (`update_metrics`, `compute_ticket_totals`, `backfill_distinct_pr_count`),
  `metrics.json` and `metrics.schema.json`; the session-correlation marker
  (`sessions/<checkout>/session.json`); per-invocation `tokens`, `role_usage`
  and `model_usage`; the transcript sections of `claude_code_adapter.py`; and
  `run.json`'s `totals`. Completion reports' Metrics line is now iterations and
  wall time. `/acs:merge-pr --pr` (exempt mode) has no post step, since the
  merged-PR count was all it recorded. Spend and tokens are Claude Code's to
  report (`/cost`, the console, usage exports). Old `metrics.json`,
  `session.json` and invocation `tokens` are ignored, and a result document's
  legacy usage fields are accepted and ignored. The hook-gate evidence file is
  unaffected.

- **No status line, no dollar-cost metering** (ADR-0103, superseding in part
  ADR-0082). `statusline.py`, `subagent-statusline.py` and `cost_sampler.py`
  are removed. So are the statusLine payload probes and the `claude_version`
  probe in `claude_code_adapter.py`, and the per-checkout cost-cursor and
  cost-sample files. The status line was acs's only source of real dollar
  figures, so run entries, ticket totals and `metrics.json` now record
  measured tokens (per role and per model) and wall-clock time, and drop
  `cost_usd`, `cost_basis`, `cost_scope`, `excluded_cost_usd`,
  `api_duration_*` and their counters. `/acs:usage` and `/acs:metrics`
  report tokens and time, and completion reports end their Metrics line at
  tokens. Old state files keep their cost fields, and nothing reads them. A
  result document may still carry `cost_usd` / `cost_basis` /
  `api_duration_ms`, which are accepted and ignored. If you wired
  `statusLine` to an acs script by hand, remove that setting. `/acs:update`
  flags it.

- **`/acs:setup` configures conventions and the CI that enforces them, and
  nothing else.** It asks for the ticket prefix, the three `formats.*`
  strings, and the convention, tests and (when an e2e suite is configured) e2e
  gates, then offers branch protection. It never writes a value equal to its
  built-in default, and it removes one an earlier run wrote (`defaulted` in
  `setup apply`'s result), so `.acs/settings.json` carries only choices.
  Settings always go to the project file. `setup detect` names any retired
  path key (ADR-0102) still sitting in a settings file.
  **Removed:**
  - The `CLAUDE.md` acs-managed guidance block. acs writes nothing into a
    consumer's `CLAUDE.md` any more, and `templates/CLAUDE.acs.md`,
    `upsert_managed_block` and the other managed-block helpers are deleted.
  - The status-line offer. `statusline.py` and `subagent-statusline.py`
    still ship; configure `statusLine` / `subagentStatusLine` by hand.
  - The scope question, the models offer, and the optional-settings batch
    (coverage, merge strategy, tracker, suites, advisories). Those settings
    keep working defaults and are edited in `.acs/settings.json` by hand.

- **Documents are found, not configured: every path setting is removed**
  (ADR-0102). `prd_path`, `architecture_path`, `requirements_path`,
  `requirements_layout`, `adr_path`, `quality_path`, `operations_path`,
  `principles_path`, `standards_path`, `artifacts.tickets_path`,
  `contracts_path` and `workspace_path` are gone from the schema,
  `DEFAULT_SETTINGS`, `/acs:setup` and every skill and agent. A skill finds
  the repo's documents the way any Claude Code session does: through
  `CLAUDE.md`, a docs index, then a search. It creates a missing one at its
  `docs/` convention (`docs/product/`, `docs/architecture/`,
  `docs/requirements/{functional,non-functional}/`, `docs/adr/`,
  `docs/quality/`, `docs/operations/`, `docs/principles/`, `docs/standards/`,
  `docs/api/`). Coordinators hand the located paths to subagents as
  constraints (`prd`, `architecture_dir`, `requirements_dir`, …). Two
  locations stay fixed because the hooks own them: ticket documents at
  `docs/tickets/<ID>/` (`acs_lib.artifacts.TICKETS_PATH`), and the workspace
  at `<main-checkout>/.acs/state-machine`. The PRD and architecture-set
  preconditions move from the pre-hook (`PRD_GATED`, `ARCHITECTURE_GATED`,
  both deleted) into the Start of `/acs:create-architecture`,
  `/acs:create-project`, `/acs:standardize-project` and `/acs:create-docs`,
  with the same refusal messages. `fanout_batches(tickets_index, candidates,
  present)` takes the doc sets the coordinator found, instead of probing
  configured paths, and `doc_set_present_on_disk` is removed. **Migration:**
  a stale key in a settings file is ignored (unknown keys are legal). A repo
  whose `workspace_path` pointed outside the checkout moves its state once
  with `migrate_workspace.py`. The `null` opt-outs (`tickets_path`,
  `adr_path`, `contracts_path`) no longer exist; say what the repo wants in
  its `CLAUDE.md`.

- **The `size` × `stakes` lane grid is retired; rigor is a delivery path judged
  once, from the plan** (ADR-0095, superseding ADRs 0030, 0031, 0032, 0033,
  0034, 0042 and 0074). The grid asked `/acs:create-ticket` to classify a change
  before anyone had read the code, then spent seven ADRs' worth of machinery
  making that guess safe to revise: an upward-only mid-flight escalation with
  exactly three triggers, a monotone verify ceiling, a 13-field escalation
  event so no lane change was silent, and a user-confirmed de-escalation writer
  unreachable without an answered clarification. Moving the decision to where
  the evidence is — `plan.md`, which names the files, the tests and the
  surfaces — makes all of it unnecessary: one judgement, one recorded reason,
  one rigor for the whole run.

  Gone with it: `ticket.json`'s `size`, `stakes` and `lane` fields and their
  mirrors on `pipeline-state.json` and `tickets-index.json`; the
  `settings.high_stakes_paths` glob list; `acs_lib/lanes.py` (renamed
  `acs_lib/planrules.py`, keeping only `classify_additive_diff` and
  `plan_approval_eligible`); `runs[-1].escalations`; and the
  `/acs:create-impl-plan` fast path on which the coordinator authored the plan
  itself with no executor spawn — that skill now runs before any path exists,
  because its output is what the path is judged from.

  **What this gives up, stated plainly:** rigor can no longer RISE mid-run. A
  plan that understates the work is caught at the next review rather than the
  next iteration, by the verifier's new `Path audit` dimension, and its remedy
  is a replan rather than a raise. The cost is bounded by that replan; what it
  buys is that every run has one rigor and a recorded sentence saying why.

- **`/acs:code` spends one full-suite run where it used to spend several.** A
  repo's test command is one artifact that usually answers several questions at
  once — did the tests pass, what is the coverage, does it clear the threshold —
  but the skill asked each as its own numbered step, and a numbered step reads
  as "run something". The executor ran the suite to reach green and again to
  measure coverage; the verifier re-ran it for tests and again for coverage; and
  resume re-ran it once per implemented spec. Each agent now reads the run it
  already has, and the executor iterates against the tests its change touches,
  keeping the full suite as a per-spec regression check rather than a per-edit
  one. On a repo with a large instrumented suite this removes most of a
  `/acs:code` run's test wall-clock; on a repo whose suite takes seconds it
  changes nothing measurable. What did NOT change is the review's basis: the
  verifier still runs the suite itself and still trusts nothing the executor
  recorded — deduplicating *within* an agent is free, deduplicating *across*
  them would remove the check that catches a padded coverage number.

- **`/acs:code`'s conditional lane-change branches move to `references/`.**
  `skills/code/SKILL.md` was 918 lines and every one of them sat in the
  coordinator's context on every run — including three branches that most runs
  never enter: the non-epic COMPLEX breakdown recommendation, the in-loop
  escalation check, and boundary-only de-escalation. They now live in
  `skills/code/references/lane-changes.md`, which the coordinator reads only
  when one of them applies, leaving SKILL.md at 742 lines. This is the first
  acs skill to bundle a `references/` directory; `shutil.copytree` and the
  git-subdir install both carry it, and the pointers use
  `${CLAUDE_PLUGIN_ROOT}/skills/code/references/...` so they resolve wherever
  the plugin is installed.

  Nothing about the contract changed: the three sections moved **verbatim**,
  which is what made the move auditable — the only test failures it could
  produce were "wrong file", never "wrong wording". Those failures then earned
  their keep twice over, by catching a block of general orchestration rules
  (XML validation, phase persistence, the no-nested-subagents rule, the
  executor and verifier agent names) that sat under the de-escalation heading
  without a heading of its own and would have been carried out of the hot path
  with it. The 21 assertions that legitimately followed the moved text now read
  the skill's full contract — SKILL.md plus its `references/*.md` — through a
  shared `read_skill_contract()` helper, because what they pin is what the
  skill says, not which of its files says it.

- **That one run goes last, after the review, and the executor's targeted set
  comes from the plan.** The verifier judges every dimension answered by
  reading — the diff, the ticket, the plan, the specs — before reaching for the
  suite, and defers the run when one of them already blocks: an iteration going
  back to the executor does not need a suite run to say so, and the tree it
  would measure is about to change. On a ticket that takes three iterations to
  come clean, that is two full suite runs not spent. It is a rule about order
  and never about skipping — a zero-findings verdict still requires a green run
  on the iteration being passed, and a red suite under a changeset that reads
  perfectly is exactly what this phase exists to catch. Coverage defers with
  the run it is read from, and `verdict.schema.json` declares the
  `{"skipped": "..."}` shape both take.

  The executor's targeted set is now read from `plan.md`'s test strategy rather
  than guessed per executor: `/acs:create-impl-plan` authors that plan and
  `/acs:code` does not plan, so which suites the work bears on is already
  answered — and a declared scope can be reviewed where an invented one cannot.

- **`/acs:code` runs the full unit suite exactly once per iteration, in verify.**
  Executors no longer run it at all: they iterate against the tests their change
  touches, and the verifier's single independent run establishes both that the
  assembled changeset is green and what the coverage is. A clean ticket now
  spends one full-suite run for the whole `/acs:code` invocation; only a ticket
  that fails review iterates.

  The saving is the smaller half of this. `states.tests` used to be the
  executor's self-report about its own work and is now the review's finding
  about that work, established by an agent that shares no memory with it — so
  the padded-coverage failure mode the executor charter used to warn about
  stops being something a report can even claim. `iter-<n>-verdict.json` gains
  optional `tests` and `coverage` objects (`verdict.schema.json`), and
  `acs_lib.derive_tests` reads them first, falling back to the execute reports
  when a verdict carries no numbers: a docs-only ticket, a run that ended
  before any verifier wrote one, or state written before the verdict carried
  them. Both fields are optional, so every verdict already on disk stays valid.

- **The /acs:code verifier no longer runs the e2e suite; `/acs:run-e2e-tests`
  owns it.** Each suite now has exactly one full-run owner, and the pipeline
  decides which: `workflows/ship.yaml` orders `code → create-e2e-tests →
  run-e2e-tests` and has no dedicated unit step, so the code verifier owns the
  full unit run and the dedicated skill owns the full e2e run. Running e2e in
  the verifier was not only the slowest suite twice per ticket — it ran
  *before* `/acs:create-e2e-tests` had written the ticket's e2e tests, so a
  green result there was a pass over a suite that was still missing them. What
  the verifier keeps is the obligation rather than the run: a spec that
  declared e2e impact with no matching e2e test change is still a blocking
  finding. `settings.e2e.per_iteration` is accordingly **accepted and inert** —
  it existed only to skip a verifier e2e run that no longer happens — and
  `post_code_test` was already ON by default under exactly the condition that
  gave the verifier its `e2e_command`, so no repo loses e2e gating by default.
  `tests/acs/test_code_single_suite_run.py` pins all of this.

- **⚠️ BREAKING: six Design-phase skills became internal legs (ADR 0091).**
  `/acs:create-docs <set|all>` is now the only user-facing command for the four
  doc-bootstrap sets, and a new unhooked `/acs:project` auto-detects bootstrap
  vs standardize and dispatches. `create-quality`, `create-operations`,
  `create-principles`, `create-standards`, `create-project` and
  `standardize-project` keep their SKILL.md, their agent trios, their pre/post
  hooks, their registered gates and their sentinels — the umbrella invokes each
  leg's Start as a genuine Skill-tool call, so every hook fires exactly as it
  would standalone — but each now ships `disable-model-invocation: true` and is
  registered under `workflows/phases.yaml`'s new `internal:` map rather than in
  a phase list. They stop being *model-invocable*, nothing more. **Migration:**
  a human or script that typed `/acs:create-quality` still works; a model will
  no longer route to it from a description, so reach for `/acs:create-docs
  quality` instead.

- **⚠️ BREAKING: hook gates no longer enforce the pipeline order.** `_require_completed` — the primitive that refused `/acs:docs-sync` until `/acs:code` had completed, `/acs:create-pr` until `/acs:docs-sync` had, and `/acs:create-design` until `/acs:create-ticket` had — is gone from `acs_lib/gates.py`. What each pre-hook checks now is exactly two things: the **inputs** that skill reads (the ticket partition resolves; `prd.md` for `/acs:create-architecture`; `plan.md` for `/acs:code`; `plan.md` + an `api_surface: true` analysis for `/acs:create-api-contract`; a configured e2e suite + at least one e2e case for `/acs:create-e2e-tests`) and a small set of **safety brakes** (the partition `.lock`; epics are still never implemented; `/acs:create-pr` still refuses a ticket whose recorded `/acs:code` run left `verifier_passed != true`, while a ticket with no code run at all is now allowed through; `/acs:merge-pr` still requires a recorded PR reference). Every skill is therefore runnable on its own, in any order, by hand. **Running out of the declared order is an advisory, not a refusal:** the pre-hook prints one stderr line — `acs: docs-sync normally follows code in ship.yaml; code has not completed for MAR-12` — and exits 0. Set `workflow.advisories: false` to silence it. **Migration:** a pipeline driven by `/acs:ship` behaves as before, because `ship.yaml` declares the same order the gates used to enforce; a script that *relied* on a gate refusing (for example, to detect "not ready yet" by exit code 2) must read `acs.py workflow next` instead.

- **⚠️ BREAKING: `/acs:ship` takes a ticket id.** The `new_request` entry path is removed: ticket creation and design are Design-phase work that runs before ship. A non-id argument is refused with `ship takes a ticket id; run /acs:create-ticket "<prompt>" (Design phase) and then /acs:ship <id>`, and an epic id with the design-and-fan-out pointer. **Migration:** replace `/acs:ship "<prompt>"` with `/acs:create-ticket "<prompt>"` followed by `/acs:ship <id>`.

- **⚠️ BREAKING: the human-facing ticket documents live in the repo, not the workspace.** `docs/tickets/<ID>/` now holds `ticket.md` (YAML front matter carrying today's `ticket.json` fields except `status`, plus `## Description`, `## Acceptance criteria` and a read-only `## Clarifications` mirror), `design.md`, `analysis.md`, `api-contract.md`, `plan.md` and `test-cases.md` — reviewable in the PR like any other doc. The **run ledger stays in the workspace**: `<skill>-state.json`, `pipeline-state.json`, phase artifacts, verdicts, locks, `active-agents`, `clarifications.json`, `tickets-index.json`. A ticket's `status` is no longer stored — it is **derived** from that ledger (`open` → `in_progress` → `in_review` → `done`), so the two can no longer disagree. `load_ticket()` still returns the same dict, reading `ticket.md` when the tree is active and falling back to `ticket.json` otherwise, so a partition written before this release keeps working unmigrated. The file-map guard treats `docs/tickets/<ID>/` as a control input: executors may not write there. **⚠️ MIGRATION:** run **`acs.py artifacts migrate`** once per repo (`--dry-run` first to see the plan), or set `artifacts.tickets_path: null` to keep the previous layout.

- **The `release` block accepts `pre_release_gate`.** A list of commands
  `/acs:release` prints verbatim as its closing reminder, in order, and never
  runs itself. It used to hardcode `python3 evals/run_evals.py --plugin acs
  --paid` — a path that exists only in this marketplace, and which stopped
  being even this repo's gate when the per-ticket paid tier was retired. A
  repo that declares no `pre_release_gate` now gets a reminder that names no
  command rather than the wrong one. **Migration:** none required; add the key
  to `.acs/settings.json` to have your own gate named.

- **`/acs:release` runs `pre_release_gate` before every cut, and stops on its
  first failure.** The commands the `release` block accepts are no longer a
  closing reminder: the skill runs each verbatim, in order, from the checkout
  root before a fresh cut edits anything, and the first non-zero exit fails
  the run before the version bump — so a release is cut only from a build
  whose gate passed, and the release PR body carries each command's exit code
  and output tail as the cut's evidence. Nothing bypasses the step. A repo
  that declares no gate is told so and proceeds. This marketplace's gate is
  `make -C evals eval-source`, `measure` and `perf`: the tier-3
  measurement now records the content digest of the tree it exercised,
  `perf` refuses a measurement of any other build (`UNMEASURED (stale)`),
  and `measure` is a no-op when a complete measurement of the identical
  build is already on disk, so re-running the gate after a fix costs exactly
  one measurement of the changed build.

- **⚠️ BREAKING: the four doc-set legs are folded into `/acs:create-docs`
  (ADR-0094).** `create-quality`, `create-operations`, `create-principles`
  and `create-standards` no longer exist as skills; `/acs:create-docs
  <set|all>` is a hooked product skill that bootstraps any of the four sets
  itself, from one declared table (`acs_lib.DOC_SETS`: settings key,
  delivery-ticket title, template directory, output files with their
  required sections, audience, upstream inputs, dependency edges). One
  `create-docs-executor` authors a set and one `create-docs-verifier` judges
  it — there is no planner (ADR-0092 class D) — with the set riding in the
  task constraints; the executor's authoring notes
  (`iter-<n>-authoring.md`) replace the former plan artifact, and the
  verifier's `plan-conformance` dimension is `authoring-conformance`. Each
  set still gets its own delivery ticket, worktree, branch and docs-only PR
  (`skill-start.py --skill create-docs --doc-set <set> --allocate`; the ticket
  records its `doc_set`), sets run in capped parallel, and a set resumes by
  its ticket id: `/acs:create-docs <ticket-id>`. The one gate — the
  architecture doc set — fires once at the Skill call. 32 skills → 28, 53
  agent files → 43, 20 hooked skills → 17. **Migration:** replace
  `/acs:create-<set>` with `/acs:create-docs <set>` (the old spelling still
  parses as a set name for one release); replace
  `models.overrides.create-<set>` with `models.overrides.create-docs`; a
  delivery ticket minted before this release resumes by its id as before.

- **⚠️ BREAKING: `/acs:code` no longer plans.** Its Plan, Plan approval, Plan revocation and Plan-artifact-resolution steps moved to `/acs:create-impl-plan` (and `agents/code-planner.md` with them, as `agents/create-impl-plan-planner.md`). `/acs:code` keeps execute → verify, the escalation triggers, the coverage gate and the full-verify boundary; its executor writes tests from `test-cases.md` when present, its verifier gains a contract-conformance check when `api-contract.md` exists, and an execution that finds the plan wrong ends `failed` with `stop_reason: plan_superseded`, which `ship.yaml`'s `on_replan` routes back to `/acs:create-impl-plan`. **Migration:** run `/acs:create-impl-plan <id>` before `/acs:code <id>`; `/acs:ship` does it for you.

- **⚠️ BREAKING: no skill has a planner any more (ADR-0092, stage 2).** The
  twelve authoring skills — `analyze-ticket`, `create-impl-plan`,
  `create-api-contract`, `create-test-docs`, `create-e2e-tests`, `create-prd`,
  `create-design`, `create-architecture`, `create-requirements`,
  `create-project`, `standardize-project` and `docs-sync` — run execute →
  verify like `create-docs` already did: iteration 1's executor surveys first
  (the former planner charter moved into a `## Survey` section of each
  executor), records the survey in `iter-<n>-authoring.md`, and authors the
  deliverable from it; an open decision returns `needs_input` before any file
  is written; each verifier gains an `authoring-conformance` dimension that
  judges the deliverable against those notes and re-opens their citations.
  The twelve `agents/<skill>-planner.md` files are deleted (31 agent files
  remain, all declared in `workflows/phases.yaml`), no skill writes
  `iter-<n>-plan.md` any more, and `/acs:create-impl-plan` keeps ADR-0074's
  lane rule with its executor in the planner's place (spawned on
  STANDARD/COMPLEX; TRIVIAL/SMALL stay coordinator-authored). A
  `models.planner` / `models.overrides.<skill>.planner` entry is still
  accepted but inert. A run interrupted mid-plan before this release does not
  resume from its `iter-1-plan.md`: re-run the skill and it surveys afresh.

- **⚠️ BREAKING: the message contract has one declaration, and delegation
  keys are typed (ADR-0093).** `validate_xml.py` no longer carries its own
  copy of `schemas/acs-messages.xsd`: it derives every element, attribute,
  enumeration and pattern from the XSD at load time, so the two cannot drift
  (the `result/@lens` drift of 2026-09-13 cannot recur). `constraint/@name`
  is now the `constraintName` vocabulary — the names the shipped agents
  actually consume, plus the open `required_sections:<file>` form — so a
  misspelled key fails validation at the coordinator instead of reaching the
  subagent as an absent value; a message naming a constraint outside the
  vocabulary is refused, and the fix is to name it correctly (or to add it
  to the XSD first). The coverage constraint is `coverage_target` everywhere
  (it was emitted as `coverage-target` and `coverage-threshold` in three
  places, which no reader matched). `phaseName` is `execute|verify` — the
  `plan` and `coordinate` phases are gone, nothing emits them since ADR-0092
  and ADR-0089 — and a `-planner` agent name no longer parses as an acs role.
  The code verifier carries `verify_lens` back as `lens="…"` on its
  `<result>`, which is how the SubagentStop hook finds a lens spawn's verdict
  file (it was declared and emitted by nothing). `skill-state.schema.json`
  declares `states` (`verifier_passed`, `plan_approved`, `pr`, `review`,
  `tests`, `merged`, `readiness`, …), `runs[].escalations` (the 13-field
  event) and `findings[].severity`; undeclared members still validate.
  **Migration:** a custom coordinator or agent that emits
  `<constraint name="coverage-target">` or `coverage-threshold` must emit
  `coverage_target`, and any message carrying `phase="plan"`,
  `phase="coordinate"` or a `-planner` agent name no longer validates —
  those phases and that role are gone (see the two entries above). A
  constraint name outside the `constraintName` vocabulary is refused: name
  it correctly, or add it to `schemas/acs-messages.xsd` first.

- **⚠️ BREAKING for local installs: the plugin source moved from
  `plugins/acs` to `src/acs`.** The marketplace manifest's `git-subdir` path
  follows it, so a consumer installing acs from the marketplace is
  unaffected; a `--plugin-dir`, `scripts/dev_install.py` checkout or CI job
  that named `plugins/acs` directly must name `src/acs`. `src/acs-evals`
  grades its sibling `../acs`. **Both moves were later reverted, before
  either shipped** — see the `[Unreleased]` entry adopting the conventional
  marketplace layout. The tree is `plugins/acs` again and the eval suite is
  `evals/`, so the `plugins/acs` paths in entries above this one read
  correctly once more. This entry is kept because it happened, not because
  it still describes the tree.

- **`/acs:create-impl-plan` on TRIVIAL/SMALL revises its own draft up to
  twice before failing.** The coordinator-authored plan used to end the run
  `failed` on the verifier's first blocking finding (ceiling 1, inherited from
  `/acs:code`); it now revises the draft against every finding and the
  verifier judges again, up to twice (ceiling 3 verify rounds, each extra
  round one verifier call), per ADR-0074's 2026-09-14 and 2026-09-15
  amendments. The 2026-09-14 PIPE-code diagnostic lost a run to the ceiling
  of 1 (a plan whose test strategy could not reach the coverage target), and
  the 2026-09-15 gate lost two setups to a ceiling of 2 — each on a one-line
  repair the coordinator could have made in a third pass.

- **`/acs:create-impl-plan` no longer asks about proposals the analysis left
  open.** With `analysis.md` at `ready_for_planning: true`, the refined- and
  missing-criterion proposals `/acs:analyze-ticket` recorded as open ledger
  entries are carried into the plan's Risks as `C-<n> open — planned as
  written` instead of being re-asked or returned as `needs_input` — which is
  what the analysis skill already promised, and what a headless run (a
  measurement, an unattended `/acs:ship`) needs to get past the step at all.
  The 2026-09-14 PIPE-code diagnostic lost its second run to exactly this.
- **`/acs:code`'s light lane gets one remediation round (ADR-0034 amended).**
  `VERIFY_ITERATION_CAP["light"]` is 2 execute→verify rounds: the single
  verifier pass the ADR describes plus the one iteration on blocking findings
  it allows. Since MAR-71 redefined an iteration as an execute→verify round,
  the old cap of 1 was the pass with no iteration — the first blocking
  finding ended a TRIVIAL/SMALL run `failed` and the executor never saw it.
  The 2026-09-14 release gate lost one of two measured SMALL-lane runs to a
  single coverage finding this way. Full stays at 3, high stakes still force
  full, and the TDD/coverage gate is untouched. The code executor's charter
  now also says how coverage is measured: one instrumented run of the test
  suite, the same measurement the verifier repeats — never topped up by
  appending manual CLI invocations to the data file.
- **The two internal legs of `/acs:project` refuse direct routing in their
  descriptions.** `create-project` and `standardize-project` now open with
  "never the answer to a user request, even one that asks to …" and name
  `/acs:project` as the only route, before describing what the leg does once
  dispatched. The old wording led with "Internal leg … not a user-facing
  entry point" and then described the audit-and-scaffold job in the same
  words a user would use to ask for it; on the 2026-09-14 gate the
  standardize leg was auto-invoked on 1 of 5 runs of its negative routing
  probe, twice in three measurements. `/acs:project` still dispatches each
  leg with an explicit `Skill(acs:<leg>)` call, which no description can
  block.
- **`/acs:create-impl-plan`'s fast lane grounds its own draft and fixes every
  occurrence of a finding.** On TRIVIAL/SMALL the coordinator authors the
  plan and revises it itself; the executor's grounding charter now binds that
  draft explicitly (state a repo fact only after checking it in this run, and
  cite the check), and the revision must correct every place a finding's
  claim appears before the last verify round. A SMALL-lane plan on the
  2026-09-15 gate wrote an uncited, wrong "coverage is not installed" in both
  `## Test strategy` and `## Risks`, fixed one, and failed at the ceiling on
  the other.
- **Verifiers police grounding for truth, not for citation precision.** The
  shared "police grounding" rule in all fourteen verifier charters now
  carries one carve-out: a citation that names the right file at the wrong
  lines or section, or a paraphrase looser than its source, is noted in the
  report, never a finding, while the cited fact holds; a source that says
  otherwise, a missing file, or an uncited repo fact still blocks. On the
  2026-09-15 gate the app-profile `/acs:analyze-ticket` spent iterations 2
  and 3 — and its whole 30-minute setup budget, to the second — on
  line-number corrections to citations whose facts were right.
- **Coordinators spawn subagents in the foreground and wait on the result,
  never on a clock.** Every reflection-loop skill's spawn instruction now
  says to pass `run_in_background: false` and, when the runtime moves the
  agent to the background anyway, to wait for its completion notification
  rather than poll with `sleep` loops. On the 2026-09-15 gate an
  `/acs:analyze-ticket` coordinator waited on its executor and its verifier
  with `for i in $(seq 1 40); do sleep 15; done` — ten fixed minutes apiece
  — and a 1800s setup ran out as iteration 2 began; 17 such loops appeared
  in 6 of 56 measured sessions.
- **The analyze-ticket executor lands `analysis.md` through Bash.** The
  runtime refuses a subagent's Write/Edit of a file named like a report
  ("Subagents should return findings as text, not write report files"), and
  `analysis.md` trips that rule on every run — 20 refused attempts across
  the 2026-09-14/15 gate sessions, each a turn lost before the same content
  landed via a heredoc. The charter now says to write and revise the draft
  with `cat > … <<'EOF'` and a `python3 - <<'PY'` substitution.
- **`/acs:create-prd`'s description says to invoke it directly.** With the
  launcher's `CLAUDE_EFFORT` no longer leaking into measured sessions (see
  acs-evals), the routing probe for a natural-language PRD request came
  back 3/5 on the 2026-09-15 gate: both misses named the skill and asked
  "Want me to run it?" instead of invoking it. The description now says the
  skill confirms scope and gathers what it needs from the user itself, so
  there is nothing to ask before running it — which is what the skill does.
- **`/acs:analyze-ticket` treats a conventional default as an assumption, not
  a blocker.** A detail the ticket's words plus the repository's conventions
  settle well enough that a competent implementer would not stop to ask —
  "prints" means stdout, a credential check is exact and case-sensitive,
  argument counts the ticket never mentions are out of scope — is recorded in
  `## Assumptions` with a proposed criterion rewrite, and the verdict stays
  `ready_for_planning: true`; `false` is reserved for a question where every
  default could build the wrong thing (a contradiction with the code, a
  design document or an ADR; a behaviour the criteria depend on that nothing
  defines; a fork in scope). The executor's verdict contract says the same.
  On the 2026-09-15 gate a two-line login ticket came back not ready on
  exactly those three defaults, on a headless run with nobody to answer.

- **The plugin moves back to `plugins/acs`, the eval suite to `evals/`, and the
  marketplace entry becomes a relative source.** `.claude-plugin/marketplace.json`
  now resolves acs from the string `"./plugins/acs"` instead of a `git-subdir`
  object carrying its own `url`, `path` and `ref`. This is the layout the Claude
  Code marketplace documentation describes, and the one tag `v0.4.9` already
  ships — the `src/` layout existed only on unreleased `main`, so no consumer
  ever installed from it and there is nothing to migrate.

  **Why the source form changed, not just the directory.** A relative source
  resolves from the marketplace checkout itself, so there is no second ref to
  keep in sync. The object form had two readers that disagree: `ci.yml`'s
  validator resolves `path` against the working tree, while the installer
  resolves it at `ref`. On 2026-09-16 `acs@gms-marketplace` could not be
  installed at all because the tree had moved to `src/acs` while `ref` still
  named `v0.4.9`, where the plugin sits at `plugins/acs` — each field
  individually correct, the pair unresolvable. That failure mode is now absent
  by construction rather than guarded against.

  **Pinning moves from the plugin to the marketplace.** The entry no longer
  carries its own `ref`, so a controlled rollout pins the marketplace instead:
  `claude plugin marketplace add globalmindsolution/gms-marketplace@v0.5.0`.
  Equivalent here, because the catalog holds exactly one plugin.

  The two `release.extra_refs` entries that rewrote `source/ref` and
  `source/path` on every cut are **removed** — a relative string source has
  neither field, and leaving them would rewrite a valid source into an invalid
  object. `tests/acs/test_marketplace_ref_resolves.py` is re-cut to assert the
  working-tree property for a string source while keeping the at-ref property
  for object sources, and gains a guard that no `extra_ref` may write into a
  string source.

  **Migration:** a consumer installing from the marketplace is unaffected. A
  `--plugin-dir`, `scripts/dev_install.py` checkout or CI job naming `src/acs`
  must name `plugins/acs`; one naming `src/acs-evals` must name `evals`.

### Deprecated

- **`/acs:test` is renamed `/acs:run-e2e-tests`.** The old directory remains for one release as an alias that forwards to the new skill, and `workflows/phases.yaml` lists it under `aliases`, never in a phase; `pipeline-state.json` still accepts a `steps.test` entry so a pre-rename ledger validates and the workflow walk still finds it. Both are unhooked. **Migration:** update any script or prose that invokes `/acs:test` — the alias will be removed in the release after this one.

### Fixed

- **review-code routes on "don't change anything" reviews.** The 2026-09-29
  release gate measured review-code at 84/100, below the 9/10 floor: a
  no-ticket branch review phrased "don't change anything" routed 0/10 and
  "no edits, just a verdict" 4/10. A kept trace showed why. The description
  said the skill "writes verdict.json", and the model declined to call it lest
  that break the user's "don't change anything". The verdict is recorded in
  acs's own state outside the working tree, and the description now says the
  skill never edits the code it reviews. Its 10 routing cases and the 7
  neighbours that name it then routed 170/170 at 10 runs each.
- **Every behaviour case loads in the eval CLI.** The CLI ends a case file's
  front matter at the first `---` it finds, even inside a quoted regex, so
  seven behaviour graders whose patterns held a markdown fence or a table rule
  failed to load. Their patterns now write the run as `-{3}`, and the free
  case check refuses any `---` inside front matter.

- **A refused gate stays refused, and `acs step start` holds the brakes.**
  - The PreToolUse(Skill) hook writes its gate evidence before it decides, and
    `acs step start` read the evidence of a BLOCKED call as
    `gate_evidence_accepted`. A coordinator that carried on past a refusal
    opened its step with the ledger calling it gated. A refusal now marks the
    evidence `refused`, and `step start` exits 2 on it whatever
    `hook_gates.when_absent` says.
  - `step start` checked the invariants and no brake. On a host that never
    fires the hook, an epic could be analyzed, an unapproved or edited plan
    implemented, a failed review opened as a PR, a merge attempted with no
    PR recorded, and a design written for a ticket not flagged
    `needs_design`. It now re-applies the pre-hook's brakes
    (`acs_lib.step_brakes`) and subject gates, before it creates any run.
  - The pre-hook created the run, pointed the checkout at it and took its
    lock before a brake could refuse. An epic refused at
    `analyze-requirements` left `run.json` and `lock.json` behind. The gate
    now judges the projected run first and writes only once every check
    has passed.
- **A second `handoff.py` on a delivery run names the skill, not `/acs:ship`.**
  With nothing left in flight, the resume fell back to `/acs:ship <id>`. A
  create-docs or standardize-project delivery run has no workflow cursor
  for ship to follow. It now names the skill whose invocation it last
  interrupted.
- **`acs run next` takes the subject, as `/acs:ship` said it did.**
  `--ticket`, `--prompt` and `--document` resolve the run the way ship's
  table describes, creating it when there is none. Before, it took only
  `--run`, so shipping a prompt, or a ticket with no run yet, stopped at
  "no current run".
- **`acs step start --args "<prompt>"` opens its run without a hook.** The
  coordinator's mandatory first action failed with "no current run" on every
  host that does not fire PreToolUse(Skill). It now resolves the subject the
  way the pre-hook does, brakes first.
- **run-e2e-tests' evidenced no-op records `nothing_to_run`.** It recorded
  `no_e2e_owed`, which is create-e2e-tests' word and outside run-e2e-tests'
  own outcome vocabulary.
- **create-project's greenfield scan agrees with `/acs:project`.**
  `/acs:setup` writes `.github/workflows/acs-*.yml` onto a repo with no
  source. `project_mode` deliberately ignores CI workflows and routed that
  repo to create-project, whose own `git ls-files` scan counted the
  workflows as sources and refused it. The scan now excludes `.github/`, and
  a test pins the two readings together.
- **Skill documents say what the kernel accepts.**
  - Seven skills told the coordinator to finish with `"status": "needs_input"`,
    and four with `"status": "handed_off"`. The post-hook refuses both (exit
    1). A stop for the user is now `interrupted` with `stop_reason:
    needs_input`. A context-pressure handoff writes no result: `handoff.py`
    finalizes it.
  - Ten skills read `context.prior_run_status`, a key the Start context calls
    `prior_status`.
  - `code/references/classify.md` called a `workflow.record_delivery_path`
    that does not exist. The delivery path is the plan contract's
    `delivery_path:` line.
  - `code/references/protocol.md` promised a `verdict` key in the iteration-2
    start context, which is not there.
  - docs-sync read the binding design and the ticket from the run directory.
    Both resolve through `acs.py artifacts show`.
  - create-design said `/acs:code` commits its ADRs, but docs-sync does
    (MAR-65).
  - create-ticket's epic fan-out cited a slice table the design template does
    not have and a Step 2 item that does not exist, and wrote child criteria
    into a `ticket.json` that `docs/tickets/` does not use (`acs.py ticket
    save` now).
  - run-e2e-tests' `no_harness` and `nothing_to_run` had two meanings each.
  - A new test, `test_skill_docs_match_kernel.py`, pins each of these.
- **A red `/acs:run-e2e-tests` run can finish.** `validate_result` demanded an
  `outcome` from every result of a multi-outcome skill, whatever its status, and
  none of `passed | no_harness | nothing_to_run` describes a failure — so the
  post-hook refused every result a red run could write and the step could
  never be finalized. An outcome is now required only of a `completed` step; a
  red run finishes `"status": "failed"` with no outcome, as its Finish now says.
- **`/acs:standardize-project`'s result is admissible.** Its Finish put
  `recommended_follow_ups` at the top level of `result.json`, which the result
  envelope refuses, so every run that followed it had its post-hook exit 1. It
  is now `states.recommended_follow_ups`, like every key a skill owns; a test
  runs the Finish example through the kernel's validator.
- **A delivery-ticket skill's run ends with the skill.** `acs step start
  --allocate` opens a run over a product skill's delivery ticket, but the skill
  is never a workflow step, so the run stayed `in_progress` with its cursor on
  `analyze-requirements` and the checkout kept pointing at it — the next
  `/acs:ship` from that checkout resumed the delivery ticket. The post-hook now
  concludes such a run (`completed` or `failed`, `concluded_by: <skill>`) and
  clears the pointer; an interrupted skill keeps its run for the resume.
- **State fragments match what their skills write.** `analyze-requirements`
  declared `needs_design` instead of `ready_for_planning`/`questions_open`,
  `create-impl-plan` typed `file_map` as an array (it is an object) and
  declared a `delivery_path` it never writes, and `create-ticket` omitted
  `prd_trace`. A test now holds every skill's Finish example to its fragment.
- **Skills read the state files that exist.** Twelve skill and reference
  documents still pointed at the pre-v0.5.0 `<partition>/<skill>-state.json`
  (`runs[-1]`) — `create-pr` at `code-state.json` — and `/acs:merge-pr`
  branched on the retired `pipeline.flow`. They now read
  `steps/<skill>/state.json` (`invocations[-1]`), and `/acs:merge-pr` finds the
  PR reference the way its gate does. A test fails on any retired path.

- **Parallel groups and sliced fan-out, fixed where they met the kernel**
  (ADR-0110).
  - **The run lock** is released by the last member of a parallel group to
    finish. The first one used to release it while its sibling was still
    writing to the ledger and the branch.
  - **SessionEnd and `handoff.py`** finalize every open step as
    `interrupted`, not only the first. A handoff with two open members now
    resumes with `/acs:ship <run>`, and its output lists them under `steps`.
    The Stop reminder names the first member with no result document.
  - **The file-map guard** lets a call from a judge or a surveyor through
    when the payload names it, even while another step's writer is live.
    With no agent named, a writer whose skill declared no map no longer
    switches the guard off for a mapped writer beside it. An outside-map
    denial lists every mapped candidate's map and is recorded on each of
    their run entries.
  - **Test results** read `implementer-integration.json` and any other
    `implementer-<slice>.json`, so the integration implementer's red suite
    can no longer derive as green.
  - **`acs notes merge`** keeps a later slice's opening prose (its repeated
    `# ` title is still dropped), closes a code fence only on the character
    that opened it, and takes a file's slice id from the role name it starts
    with, so `authoring-web-app.md` is `web-app` alone or beside
    `authoring-web-api.md`.
  - **`docs-sync` in the shipped group** runs its drift review only after
    `create-e2e-tests` has committed for the last time, so it judges the
    final diff.
  - Removed `filemap.active_executor`, which nothing called.

- **`/acs:setup` no longer leaves a repo broken or a gate that always fails.**
  `apply` now checks what it is about to write before writing anything, and
  on a refusal writes nothing at all: an invalid custom format used to land in
  `.acs/settings.json` first and be validated after, which left every other
  skill refusing to start; and the tests or e2e gate used to install with no
  command to run, report `ok: true`, and hand its check to branch protection —
  a required check that failed every PR. `detect`'s `default_branch` is now the
  remote's default (else `main`/`master`, else null) rather than the branch
  checked out, which had aimed the branch-protection call at a feature branch;
  `current_branch` is reported beside it. The suggested next steps are read
  from the repo's `ship.yaml` instead of a list that still named the retired
  `/acs:test`. The skill passes its answers on stdin instead of leaving an
  `answers.json` in the repo, skips questions the request already answered,
  and mentions the tracker linkage conventions only when a tracker is set.
  The `commands` renderers moved to `setup_wizard_commands.py` (re-exported)
  to keep `setup_wizard.py` under the 800-line budget.

- **`/acs:create-docs` no longer crashes at Start** on every fresh run. Its
  Start snippet read `lib.DEFAULT_MAX_PARALLEL`, which went away when
  `ship.yaml` lost `max_parallel` (ADR-0096); the resulting `AttributeError`
  was not the `WorkflowError` the snippet caught. The cap is now the skill's
  own constant, 2, which is what the README always said.

- **The coordinator's lens merge pass is the adversarial merge pass, not a
  "confidence-scoring" one** (MAR-584). Three live documents —
  `plugins/acs/agents/code-verifier.md`, `docs/requirements/functional/skills.md`
  and `docs/requirements/functional/reflection.md` — described the `complex`
  path's post-lens merge as a "confidence-scoring/adversarial" pass, naming a
  mechanism that has never existed anywhere in acs: no 0-100 scale, no
  threshold, no numeric confidence value. **The adversarial half is accurate
  and unchanged.** The coordinator procedure in `code-complex/SKILL.md` still
  corroborates a finding raised in substance by 2 or more lenses, still
  re-scrutinizes a single-lens finding against its cited evidence itself, and
  still records any downgrade in that lens's own verdict before
  `acs.py verdict merge` unions the four — which is what ADR-0067 decided, and
  what the v0.4.6 `### Changed` entry below already called "a coordinator
  adversarial merge pass". **Naming only, zero behaviour change:** no skill
  leg, no agent dispatch and no `merge_lens_verdicts` logic moved, and each
  document keeps its surrounding claims verbatim — 4 parallel independent
  lenses, each reading its own evidence source, coordinator-performed rather
  than subagent-performed, before findings count. A regression pin in
  `tests/acs/test_doc_fact_pins.py` fails if any of the three calls the pass
  "confidence-scoring" again, matched with newlines normalised because one of
  them split the phrase across a line break.

- **The verifier's dimension 14 runs on `standard` again.** `Regression-risk
  (git-history)` was gated on the task carrying a `verify_lens`, which was a
  faithful proxy for "full depth" while full depth always meant the multi-lens
  review. ADR-0095's `standard` path is deep AND single-pass, so the proxy
  broke: `code-standard/SKILL.md` says all 16 dimensions including this one,
  while the verifier would have skipped it for want of a lens. It now reads
  `delivery_path` from `pipeline-state.json` for itself — the same fresh,
  from-disk read dimension 16 makes — evaluating on `standard` and `complex`,
  skipping on `trivial` and `small`, and evaluating when no path is recorded,
  because `/acs:code` dispatches a missing answer to the `standard` leg and a
  missing answer must not buy a cheaper review.

- **`/acs:create-docs` and `/acs:project` can start their legs again.** Both
  entry points dispatch each leg with a real `Skill(acs:<leg>)` call, and all
  six legs (`create-quality`, `create-operations`, `create-principles`,
  `create-standards`, `create-project`, `standardize-project`) carried
  `disable-model-invocation: true`. That flag is enforced by the CLI, which
  refuses the Skill call outright — `cannot be used with Skill tool due to
  disable-model-invocation` — so neither fold could start a single leg;
  `/acs:create-docs all` was dead on arrival. The flag was reached for to make
  a leg "not user-facing", but it does the opposite of that: it leaves the
  slash command working and blocks the programmatic dispatch. What keeps a leg
  out of a user's way is its **description** ("Internal leg of /acs:<entry>,
  not a user-facing command"), which is what steers routing, and that is
  unchanged. `install-hooks` and `update` also drop the flag and are now
  model-invocable like every other skill. No skill sets it any more, and
  `tests/acs/test_skill_contracts.py` now fails if a skill named by any
  `Skill(acs:…)` call is made non-invocable again.

- **`/acs:release` no longer discards hand-written release notes.** `bump`
  wrote the generated ticket-title section over everything under
  `## [Unreleased]`, so a repo that writes its release notes there — every
  breaking-change entry, every migration step — published a list of ticket
  titles instead and lost the notes in the same commit. It now refuses a
  non-empty body unless `--unreleased` says which is meant: `promote`
  publishes that body under the dated heading (and is itself refused unless
  every merged ticket since the last tag is already covered by it, so no
  ticket goes unmentioned), `replace` keeps the previous behaviour. An empty
  body needs no flag and behaves exactly as before. **Migration:** add
  `--unreleased replace` to any script calling `bump` against a repo whose
  `[Unreleased]` carries scratch notes; `/acs:release` asks for the choice
  itself.

- **`/acs:release`'s idempotency probe fails closed when the forge cannot be
  asked.** `release_notes.py status` resolves `open_pr` through one
  `gh pr list` seam, and that seam returned `None` for every outcome —
  including `gh` missing from PATH, expired auth, a 403 on a managed session,
  a rate limit, or output that is not JSON. `None` means "there is no open
  PR", which is this skill's whole re-run safety (Step 2), so an unevaluable
  probe read as "no cut in flight" and the next step opens a second release
  PR for a version that already has one. Worse, a missing `gh` did not even
  get that far: `subprocess.run` raised `FileNotFoundError` and the mandatory
  first call of the skill ended in a Python traceback. The seam now raises,
  `status` exits 2 with gh's own words in its JSON `error`, and the skill
  stops instead of cutting. `None` is now reserved for the one case that
  means it: gh answered, and the list was empty. This is ADR-0088's critical
  class applied where the policy already put `gh pr list` — an unevaluable
  gate is never treated as passed. **Migration:** none; a repo whose `gh`
  works sees the same JSON as before.

- **`validate_xml.py` accepts the `lens` attribute on `<result>`.**
  `acs-messages.xsd` has declared `lens` (`A`|`B`|`C`|`D`, naming which
  full-depth review lens a verify result belongs to) since the four-lens
  verifier landed, but the in-process validator's `ALLOWED_ATTRS` mirror was
  never updated, so every lens-tagged result a verifier emitted was refused as
  having an undeclared attribute — on the only validation path a stdlib-only
  interpreter has. The value is now checked against the enumeration too, and a
  new bidirectional drift guard recomputes the whole mirror from the XSD at run
  time, in both directions, so the next attribute added to the schema cannot
  drift the same way.

- **`acs verdict show` refuses a verdict that is not about the run it was
  asked for** (MAR-573). `cmd_verdict_show` called `validate_verdict` with
  only `lens` and `ticket_id`, so the `skill` and `iteration` freshness
  comparisons were dead at that call site — the validator skips a check whose
  expectation is `None` — and a document whose own fields named another skill
  or another iteration came back as `{"ok": true, "passed": true}`. That
  contradicted the rule the validator's own docstring states: iteration 1's
  clean verdict copied onto iteration 3's path is not iteration 3's verdict.
  The command now passes `skill=args.skill` and `iteration=args.iteration` —
  the same two values it already used a line earlier to choose the file — so
  the document is validated against the path it was read from. **No new
  branch and no new error path:** the existing `die("verdict show", "the
  verdict at %s is not usable: %s" …)` carries the two newly-enabled checks,
  so a mismatch now exits 2 with `verdict iteration is 1 but this is 3 -- a
  verdict is evidence only for the run that produced it` and an empty stdout,
  in place of exit 0 and a `passed: true` body. **The blast radius was
  read-only:** the two call sites that decide anything — `acs_lib/derive.py`'s
  `verifier_passed`, which the `/acs:create-pr` gate reads, and
  `acs_lib/lifecycle.py`'s SubagentStop hook — already passed all three
  arguments, so no gate was ever bypassed, and any document this command
  newly refuses was already refused by both of them. **The one behaviour
  change worth a reviewer's attention:** because `--skill` defaults to `code`
  and `--iteration` to `1`, a bare `acs verdict show` is now strict too — a
  document sitting at the iteration-1 code path whose own `skill` or
  `iteration` disagrees is refused rather than reported as a clean pass. That
  is the defect being fixed, not a regression. **Migration:** none.

- **`acs.py` and `acs_lib/lifecycle.py` come back under the 800-line budget**
  (MAR-572, follow-up to MAR-531). Both crossed E1's budget on `main` while
  MAR-531's own PR waited: `acs.py` grew a command group per ticket
  (`readiness`, then `pr` and `tracker`) to 1054, and `lifecycle.py` reached
  960 as the MAR-528/529 hook work landed. MAR-531 splits
  `metrics_render`/`metrics_aggregate`/`release_notes` and touches neither of
  these, so its own `test_module_line_budget.py` failed on two modules outside
  its scope. **Pure code motion, no behaviour change**, cut at seams the source
  already marked: `lifecycle.py`'s "The executor file map (MAR-529)" section
  becomes `acs_lib/filemap.py` (960 → 669), and `acs.py`'s 24 `cmd_*` handlers
  become `acs_commands.py` with the helpers they share in `acs_cli.py`
  (1054 → 350). The dependency runs one way in both cases — `filemap` reads the
  active-agent records `lifecycle` writes and `lifecycle` reads nothing back;
  `acs_commands` imports the helpers rather than the entry point — so neither
  split needed a new abstraction to break a cycle. `_warn`/`_note` moved to
  `_common.py` because both halves of `lifecycle` used them. **Every name stays
  where callers already find it:** `acs_lib/__init__.py` re-exports the nine
  file-map names from `.filemap`, and `acs.py` re-exports all 24 handlers plus
  the six helpers, so `lib.file_map_guard`, `acs.cmd_context` and
  `python3 .../acs.py <cmd>` all resolve unchanged. Siblings rather than
  packages, as MAR-531 did, because three SKILL.md files invoke these by path.
  **Migration:** none.

- **Review follow-up on MAR-521's CLI defects.** Three corrections and the
  coverage the original change lacked. (1) A failed `claude --version` probe
  was negatively cached for the life of the process: the memo was consulted
  whenever the disk cache was not stale, and a failed probe writes no cache
  file, so `not stale` was trivially true for the absent file and the
  memoised `None` came back forever — `claude` appearing on PATH a moment
  later never took effect, the opposite of the "a failure is no longer cached"
  the change claimed. The memo may now only answer with a successful probe.
  (2) `/acs:code`'s stakes-recommend recipe wrote `<default-branch>` inside an
  executable bash block, which bash parses as REDIRECTIONS: that command was
  skipped, the other two still emitted, and the pipeline still exited 0 — so
  `stakes recommend` saw a partial path set and could return `normal` where it
  owed `high`, the exact silent under-trigger the recipe exists to prevent.
  The anchor is now a shell variable with `:?`, so an unset value fails loudly.
  (3) The headline caching fix had no test at all, and
  `test_gate_does_not_touch_the_session_marker` passed against the defect it
  named, because the root guard and `record_marker=False` shadow each other
  whenever a marker already exists; the isolating case (no marker on disk) is
  now covered, along with failed-probe recovery, an unwritable cache, and the
  temp-file cleanup.
  **Correction to MAR-521's own migration note:** it says "none", but
  `ticket save` is now a MERGE (a caller can no longer remove a field by
  omitting it) and the unknown-ticket refusal changed from "no active
  partition for X" to "no partition for X", which breaks any external caller
  matching that string. The `acs-cost-metering` flow doc is also corrected:
  the marker write is no longer unconditional.
- **The repo's model pin is guarded from both directions, and the guard says so
  where it is read** (review follow-up to #509). This repo runs its executor on
  a stronger model than `/acs:setup` recommends; that choice is a repo-local
  entry in `tests/acs/test_settings_models_pinned.py`'s `REPO_OVERRIDES`, and
  it must never be pushed into `RECOMMENDED_MODELS`, which is what a fresh
  `/acs:setup` offers every other consumer repo. The override test already
  failed an entry the recommendation had CAUGHT UP with; it now also fails one
  the recommendation has moved PAST, since a pin on a retired id has nothing to
  catch it at spawn time. The second property was enforced but undocumented,
  and it falsified the file header's claim that a new model generation is "a
  change to the constant, not to this file" -- for an overridden role it is
  both, and the header now says which. Every remedy stays repo-local: nothing
  here can reach `RECOMMENDED_MODELS`, which is the decoupling #509 existed to
  make. One correction to that PR's stated reasoning: two paths were dropped
  from the `RECOMMENDED_MODELS` comment as "paths a consumer install does not
  have", which is true of `tests/acs/...` but NOT of `.acs/settings.json` --
  every consumer has one; it is the file `/acs:setup` writes. The removal was
  right on its other ground (one repo's choice is not the plugin's
  recommendation); only the reason was wrong.

- **The five undocumented Claude Code interfaces measurement rests on are isolated behind one adapter** (MAR-520, completing epic MAR-500/E0). Hook-envelope fields, the transcript JSONL record shape, `attributionSkill`/`attributionAgent`, the subagent transcript directory layout, and the statusLine payload keys were spelled out independently in `usage_reader.py`, `cost_sampler.py`, `acs_lib.py`, `statusline.py` and `subagent-statusline.py`; an upstream rename therefore broke measurement in five places, each degrading its own way. They now live once in `claude_code_adapter.py`, whose accessors are **total** — a malformed, absent, or wrong-typed value yields `None` or a documented default, never an exception, so callers measure instead of validating Claude Code's output. Degradation goes through a **single switch**, `unavailable(reason)`, which logs the reason (JSONL to `$ACS_DEGRADATION_LOG`, rotated at 256 KiB; stderr only under `$ACS_DEBUG`, so a status line stays quiet) and returns it — every `"unavailable"` in a metrics artifact now traces to one call site. Each cost sample additionally records **`claude_version`** (cached with a 24-hour TTL beside the sample log, probe bounded and failure-tolerant), so a future payload-shape change can be dated against the build that introduced it. `tests/acs/test_claude_code_adapter.py` pins the eight distinctive interface literals as adapter-exclusive by AST inspection, so the drift cannot silently return; ADR 0082 carries an append-only amendment. **Migration:** none — no settings key, schema, state-file shape, or artifact rename. One visible behavior change: a `statusLine` payload that is valid JSON but not an object now renders the ordinary fallback line (model + cwd basename) instead of `statusline.main`'s last-ditch `Claude` literal, which still stands for anything that genuinely raises.

- **`acs.py` is the single deterministic entry point** (MAR-521, first child of epic MAR-501/E1). ADR 0001's rule is that a skill reaches Python through a CLI; the SKILL.md files broke it in one direction — they named `acs_lib` functions (`derive_lane`, `guard_axes`, `escalate_lane`, `save_ticket`, `update_pipeline`, `update_index`, `record_escalation_event`, `recommend_stakes`, `confirm_deescalation`) with no command to reach them, so a coordinator improvised heredoc Python. Each is now a subcommand that takes flags and prints one JSON object: `context`, `gate`, `lane derive|rank|escalate|apply|deescalate`, `stakes recommend|guard`, `ticket show|save`, `phase validate`, `slug`, `fanout batches`, `doctor`. **The persistence sequence is one command, not four.** `lane apply` performs guard → escalate → `save_ticket` → `update_pipeline` → `update_index` → `record_escalation_event` in exactly that order, so a caller cannot half-perform it; when the audit write fails the axes are already durable and the command says so and exits 2, which is the detectable state the ordering exists to produce. `ticket save` refuses to move `size`, `stakes` or `lane` — those go through `lane apply` / `lane deescalate`, which carry the guard and the event. `start`, `finish` and `plan check` forward argv to `skill-start.py`, `pipeline-step.py` and `plan-approval.py`, which stay the implementation and stay callable directly, so no behaviour was reimplemented and none could drift. **Migration:** none — every existing script, flag and exit code is unchanged; `acs.py` is an addition.

- **`acs_lib` is a package, and its duplicated logic is table-driven** (MAR-522, second child of epic MAR-501/E1). The 2,989-line god-module carried settings, git, locking, the state ledger, gates, the post-hook, lane math, CLAUDE.md templating, PR classification, toolchain probing and fan-out; it is now eight domain modules behind a facade — `_common`, `settings`, `repo`, `lanes`, `state`, `metrics`, `setup_helpers`, `gates` — each under 600 lines. `import acs_lib as lib` still resolves **all 197** names it did before, verified by diffing the module surface against the pre-split original. The duplication went with it: six gates requiring `hld/tech-stack.md` (three copies of the body, four one-line functions) are one `_require_architecture_doc_set` plus an `ARCHITECTURE_DEPENDENT_SKILLS` table; three identical markdown heading scanners are one `markdown_headings.py`, which imports `re` and nothing else so the dependency-light CLIs and the pure plan-approval predicate can share it without taking on the kernel; the three token apportioners are one `_apportion_by_tokens` parameterised by field names and whether unattributed entries are excluded; and the cost and API-duration folds in `compute_ticket_totals` are one `_fold_measured` over a `_MEASURED_FOLDS` table. **Migration:** none for callers — no setting, schema, state shape or artifact changes. **One internal contract did change:** a name imported into a sibling module binds at import time, so `mock.patch.object(lib, "write_json")` no longer reaches a caller that already imported it. Patch the module that uses it — `lib.state.write_json` — or, for a stdlib module, patch the shared object as before (`lib.subprocess`). The facade docstring says so at the point of use.

- **Four more hook events are bound, so four more coordinator instructions became enforcement** (MAR-528, fifth child of epic MAR-501/E1). acs registered exactly two events — `PreToolUse` on `Skill`, and `SessionEnd`. Everything else the pipeline needs at a lifecycle boundary was prose in a SKILL.md, and an instruction a model must remember is a request, not an enforcement point. **`SubagentStop`** (matcher `^acs:`) now validates the subagent's returned XML against `acs-messages.xsd` and writes the phase snapshot the coordinator wrote by hand, at a path taken entirely from the message's own `skill`/`phase`/`iteration` attributes — an invalid message sends the subagent back with the errors, at most `BLOCK_LIMIT` (2) times, after which the coordinator records the failure. **`Stop`** refuses to end a turn that left a run `in_progress` with no result document, naming the exact finish command and the handoff alternative. **`PreCompact`** writes `<partition>/handoff-context.md` from the ledger — the ticket, the pipeline, the in-flight run, open clarifications and the finish command — because compaction is the moment the conversation stops being the record. **`SubagentStart`** (matcher `^acs:`) records the running agent in `<partition>/active-agents/<agent_id>.json` — one file per agent, because a single shared document would have made every writer read-modify-write it and the parallel executor fan-out is exactly when two of these hooks run at once; MAR-529's file-map guard reads it. The matchers are anchored on the plugin scope deliberately: unanchored, the subagent events would fire for `Explore`, `Plan` and other plugins' agents and try to file their output as an acs phase artifact. **These four fail OPEN**, the opposite of the gate — `dispatch.py`'s `run_lifecycle` turns anything raised into exit 0 plus one stderr line, because a bookkeeping bug that ends a session costs more than the bookkeeping — and both blocking hooks give up after `BLOCK_LIMIT`, since a session that cannot stop is worse than a run SessionEnd will mark `interrupted`. **Migration:** none — no settings key, schema or artifact rename, and every SKILL.md's own persist step stays correct (it is still required for work a coordinator performs inline, where no subagent runs). One thing to know: a subagent that omits `iteration` is claiming iteration 1 (the schema's default), and the hook now says so on stderr when that would overwrite a different message.
- **State writes and locks fail closed** (MAR-530, fourth child of epic MAR-501/E1). The `O_EXCL` guard around every repo-level read-modify-write (`tickets-index.json`, `metrics.json`, `counters.json`) spun for ten seconds and then **ran the write anyway**, so the guard covered every case except the one it exists for — a concurrent writer holding it — and the clobbered update left no trace. For `counters.json` that meant two sessions could be handed the **same ticket id**. Exhaustion now raises `GuardTimeout` and writes nothing; the two copies of the spin loop are one `repo_guard` context manager whose budget is operable through `$ACS_GUARD_ATTEMPTS`. In `post-<skill>.py` the refusal exits 1 and names which half landed (run, `ticket.json` and `pipeline-state.json` are already durable; the index self-heals on the next post hook; that run's tokens and cost are lost from `metrics.json`) and says not to re-run the hook, which would append a second run entry. **The ticket lock's limits are now stated rather than implied:** `lock_staleness` returns a verdict *and its basis*, and documents that outside the same-host/integer-pid case there is **no liveness signal at all** — the recorded pid belongs to another machine's namespace and is deliberately not probed — so the verdict degrades to a 24-hour timeout under which a live holder elsewhere eventually reads as stale and a dead one reads as live until then. `check_lock`'s message carries that basis. Breaking a lock is no longer "delete the file": **`acs.py lock force-unlock --reason "…"`** requires a reason and appends who, from where, why, and the staleness verdict it did not obey to the ticket's append-only `lock-events.jsonl` *before* removing the lock, and **`acs.py lock status`** prints the same view read-only. **Migration:** none — no settings key, schema or artifact rename. One behaviour change to be aware of: a write that previously proceeded under contention now raises, and `_guarded_repo_write` / `allocate_ticket_id` callers see `GuardTimeout` (a `GateError`, so the pre-hook reports it as a blocked skill rather than a traceback).

- **Fail-closed reaches the callers, and the stale-guard reclaim stops failing open** (review follow-up to MAR-530). Seven defects found reviewing the fail-closed switch, all downstream of one fact: `GuardTimeout` was caught at exactly **one** of its ten call sites. Everywhere else it escaped as a Python traceback and exit 1, against a CLI contract that documents `acs <command>: <reason>` and exit 2 — and at three of them the `release_lock` sat *after* the call that now raises, so the ticket was left locked by a process about to exit. `skill-start` releases the lock it took and refuses cleanly; `handoff` releases in a `finally`, because releasing the lock **is** the handoff and a `handed_off` run behind a held lock is unresumable by anyone; the `SessionEnd` safety net releases in a `finally` too, since dispatch swallows what it raises and a refusal there exited 0 with the lock held and nothing said. `acs.py` reports any uncaught `GateError` as exit 2, and `lane apply` now records the escalation **audit event** even when the index write is refused — the event has no other source, while the index entry is rebuilt from `ticket.json` by the next write to it. The `post-merge-pr` refusal no longer tells the operator "it self-heals": merge-pr is the terminal post hook, so nothing runs after it, and the message names what is durably missing (index row, partition archive, session pointer, parent-epic completion) instead. **The stale-guard reclaim was the fail-open path this ticket missed:** a waiter removed the guard of a *live* holder once its mtime passed a fixed 30 seconds and proceeded, putting two writers inside the critical section, after which the displaced holder's `finally` unlinked the *new* holder's guard. Worse, `$ACS_GUARD_ATTEMPTS` — documented as the remedy for slow shared storage — widened that hole rather than the patience. A reclaim now requires **both** that the guard outlive twice the configured budget **and** that its recorded holder (the guard file carries the writer's pid and hostname) is not a live process on this host; a holder unlinks the guard only while it is still its own; and the budget is clamped, since a spin longer than the pre-hook's own 25-second bound is a configured hang. `lock-events.jsonl`, an append-only **audit** artifact, ships with the JSON Schema its nine siblings already had, with `event` as the declared discriminator between its two entry kinds. **Migration:** none. The living requirements, `c4-component.md`, `contracts.md` and `lock.schema.json` no longer describe the guard as best-effort or stale-lock recovery as manual-only, and `ship/SKILL.md` now says to surface the force-unlock message rather than run it — breaking another session's lock is the operator's call.
- **`acs.py`'s first review pass: four defects that shipped green** (follow-up to MAR-521). **`acs gate` destroyed the session marker.** It routed through the hook path, whose `record_session_marker` faithfully persists a synthetic payload's absent `session_id`/`transcript_path` as null — overwriting the real marker, so the NEXT run measured as unavailable. `run_pre_payload` gains `record_marker`, and a command that asks "would this gate pass?" no longer pretends to be a `PreToolUse` event. **`ticket save` overwrote the document wholesale**, so a partial patch — what a model-driven caller builds — silently dropped title, type, status, parent and children and blanked the index row that `gate_code` and `fanout_batches` read; it is now a merge over the stored ticket. **`lane deescalate` reported a bare exit-2 refusal after the lowering writes had already landed** (`confirm_deescalation` persists before recording its event), hiding a durable rigor-lowering change with no audit event; it now reports what actually landed, as `lane apply` already did. **`lane apply` materialised `size: "trivial"`** when the ticket had no size axis, using the upward-only guard to persist the lowest possible value. Also: the no-op path printed effective axes that were never written (a caller branching on `stakes` read a raise that did not happen) and omitted the documented `event` key; `context --ticket` reported a non-existent partition as real (now carries `exists`) and dropped `checkout_id`/`repo_dir` it advertised; `doctor`'s `ok` was hardcoded `True` while `missing` was non-empty, and it ran the whole toolchain probe twice; `acs.py lane` printed the root help instead of that group's; and `code/SKILL.md`'s trigger-(b) recipe fed `git diff --name-only`, which lists only unstaged tracked edits — a newly created `auth/session.py` never fired the "deterministic" trigger. The resolve → find → refuse-if-archived sequence that `clarify.py`, `plan-approval.py` and `acs.py` each spelled out separately is now `acs_lib.resolve_active_partition`, which also distinguishes "no partition" (absent) from "no active partition" (archived). **Migration:** none.

- **The `claude --version` provenance probe, corrected** (review follow-up to MAR-520). `claude_version` checked its in-process memo behind an `elif`, so the memo was skipped whenever a `cache_path` was given: every disk-cache miss — an unwritable directory, a cold start — re-spawned the 10-second-bounded subprocess, on `statusline.main`'s pre-print path (measured: three calls, three spawns). It now answers from the memo unless the cache is genuinely **stale**, which still re-probes, so the TTL keeps meaning what it meant. A failed probe was also written to the cache as `{"version": null}` and read back as a valid hit, negatively caching the failure for the full 24 hours; a failure is no longer cached at all. The cache write uses `mkstemp` rather than a fixed `<path>.tmp`, which two sessions in one checkout could truncate for each other, and unlinks the temp file if the write fails. `api_duration_scope` carried a bare literal while its `cost_scope` twin went through `cc.unavailable`, so half of each degradation was missing from `$ACS_DEGRADATION_LOG` and the "every unavailable traces to one call site" claim was false as shipped: both now take the same switch result, logged once. The `total_cost`/`total_api_duration` key patterns moved into the adapter, where the structural guard can see them — a regex source is not a string literal it can match. The cost-sampler tests now stub the probe instead of exec'ing whatever `claude` sits on the runner's PATH. **Migration:** none.
- **merge-pr's readiness review is a pure function, not prose** (MAR-524, third child of epic MAR-501/E1). `merge-pr/SKILL.md` described four readiness dimensions and left the model to rebuild a decision table from `gh pr view --json` on every run, so two runs over the same PR could reach different verdicts and neither would be reviewable. `acs_lib.readiness.merge_readiness` is that table — a **pure function** of the parsed `gh pr view` document plus the exit status of `gh pr checks --required`, performing no I/O, so a verdict is reproducible from a recorded fixture with no network. **`acs.py readiness --pr N`** (or `--from FILE`, replaying a recording of the same shape) prints the four `dimensions`, the non-required checks as `info_findings`, and one `verdict`: `ready`, `update-branch` (only the base is ahead and the other three pass — the BEHIND carve-out), or `blocked` (with the `stop_reason` sentence ready for the result document). Two rules that were previously left to the reader are now explicit: an entry in `statusCheckRollup` that is unreadable or still running is **pending, never passing**, and a `mergeable` of `UNKNOWN` **fails** rather than merging on no evidence. The skill's prose keeps what a coordinator cannot derive from the JSON — ADR-0028's require-APPROVED-for-all rationale and its G26 resolution, the solo-maintainer gap, the E2E-suite-as-required-check note, and the REPORT-ONLY stop — and stops restating the field-level rules. The `gh pr view` shell-out moved into `acs_lib.gh_pr_view` so `skill-start.py`'s `--pr` mode and this command share one copy of the missing-gh message and the failure classification. **Migration:** none — no settings key, schema, or `merge-pr-state.json` shape change; `ci`/`approvals`/`conflicts`/`protections` remain the complete set.
- **PR-metadata fill and tracker sync are commands, not recipes** (MAR-525, tenth child of epic MAR-501/E1). `create-pr/SKILL.md` spent ~95 lines walking the model through label, assignee, reviewer and Project-field writes; `create-ticket/SKILL.md` ~125 on the same shape for tracker sync. Every step is mechanical — a `gh` call, a case-insensitive name match against the board's own field list, one finding when the board does not define the field — and all of it was re-derived on every run. **`acs.py pr metadata fill --pr N`** now performs create-pr step 6a whole: assignee, the ticket-type label alongside `ACS`, the CODEOWNERS-derived reviewers with the author dropped, the Project item, and Status plus Priority / Story Points / Parent from the board's own field list. **`acs.py tracker sync --ticket … --ticket …`** performs create-ticket step 5's batch: issue creation, labels, assignee, milestone, Project membership, `Type`/`Status` and the same Group-B fields; `--dry-run` prints the set it would sync (applying the product-flow and already-synced exclusions itself, which is what stops a `--fan-out` run re-creating its root as a duplicate) and writes nothing. **Both failure policies are preserved exactly and are now checkable:** the PR fill is non-critical throughout — a failure is one `info` finding carrying the command, and the next sub-step still runs — while tracker sync is critical per ticket and soft per batch, so a failed `gh issue create` is an `error` finding naming the ticket, its error and the canonical `gh_failure_hint`, `replayable: false`, and the batch continues with that ticket's `external` left unset for a retry. The resolvers are pure and the `gh` runner is injectable, so **every arm is exercised from a recorded transcript with no forge** — including the ones that only fire when a board lacks a field or one call in five fails. `--gh-replay FILE` gives the CLI the same seam. The jira path stays prose: it goes through `acli`, not `gh`. **Migration:** none for behaviour, but note that eight prose-conformance tests from MAR-101/102/103, MAR-75 and MAR-84 were **re-pointed at the implementation** rather than deleted or loosened — a prose assertion against a skill that no longer carries the recipe would either fail or, kept alive by weakening it, assert nothing. Each keeps its original acceptance criterion; only where it is read changed.

- **The forge's two flows say what they actually did** (review follow-up to MAR-525). Ten defects found reviewing the extraction, all in the seam between "the call succeeded" and "the write landed". `tracker sync` now treats each partition's `tracker-body.md` as a **precondition**: a missing body fails that ticket with one finding naming the path instead of handing `gh issue create` a path that is not there, and the `create-ticket` executor charter — the document that actually runs the command — now says to write it. A `gh issue create` that exits 0 without printing an issue URL is a **failed** ticket rather than a synced one with an empty key, because `record-external` would otherwise persist `""` and `sync_candidates` would exclude the ticket from every future retry. Any unexpected exception inside a per-ticket sync is caught in the batch loop, so "reported without aborting the batch" now holds for more than a non-zero exit — an issue that *was* created can no longer be lost with the traceback. Every finding is stamped with its `ticket_id`, which is what the charter always told the coordinator to record per ticket, and every degraded call carries the `hint` ADR-0088 requires, so a 403 "GitHub access is not enabled for this session" is no longer indistinguishable from a mistyped label. The `command` string each finding carries is documented as ready to re-run, so it is now **shell-quoted**: a milestone of `Q3 2026; rm -rf /tmp/x` replays as one `gh` call with one odd argument, not as two commands (the executed calls were always argv, never `shell=True`). Reviewer selection drops the author by a **normalised** login — leading `@` stripped, case folded, `@me` resolved with `gh api user`, `--author` optional — because the owners are comma-joined into one `--add-reviewer` call that GitHub rejects whole when it names the author, which meant nobody was requested at all. `milestone` is now declared in `ticket.schema.json` and `settings.tracker`, so the arm that writes it is reachable for a real ticket and not only for a fixture that invented the key. **Migration:** none. The `hint` and `ticket_id` keys are additions to a finding shape the skills already documented; a `tracker sync` run against a partition whose body was never written now reports that ticket as `failed` where it previously failed anyway, with a worse message.

- **The verifier writes a verdict the kernel reads** (MAR-527, seventh child of epic MAR-501/E1). `verifier_passed` — the single field the `/acs:create-pr` gate turns on — was asserted by the **coordinator**. The verifier is the only role that knows the verdict and already writes a full report, so the coordinator was transcribing a conclusion it did not reach, and the gate checked whether a model had written `true` rather than whether a verifier had passed. The verifier now writes `phases/code/iter-<n>-verdict.json` (lens-scoped on full depth) with a per-dimension result table — by the numbers in `agents/code-verifier.md`, where `n/a` is a real answer, not an omission — plus its findings and `passed`. **`passed` is derived, never asserted:** it is true exactly when no finding is `blocking`, and `acs_lib.verdict.validate_verdict` rejects a document that claims otherwise — in both directions, including a dimension marked `fail` with no blocking finding to match, so the table and the findings cannot disagree about what happened. **The SubagentStop hook runs that validator** (MAR-528), so a verifier that writes no verdict, or an unusable one, is sent back rather than believed — at most `BLOCK_LIMIT` times, after which the coordinator records the failure with the errors named. `acs.py verdict show` reads and validates one; `acs.py verdict merge` builds the iteration's verdict from the four full-depth lens verdicts as the conjunction of `passed`, the union of findings and the worst result per dimension — arithmetic over the lens files, not a second opinion — so the coordinator *invokes* the merge instead of authoring a verdict. `verdict.schema.json` ships the shape and says in its own description which rule it cannot express and which function carries it. `info` findings are reported and carried and never gate, unchanged. **Migration:** none yet — `states.verifier_passed` is still the create-pr gate and is still written by the coordinator, now *copied* from `acs.py verdict show`'s `passed` rather than concluded from a findings count. MAR-523 removes the copy by deriving the field in `acs finish`.
- **The executor file map is enforced by a hook, not requested in prose** (MAR-529, sixth child of epic MAR-501/E1). "Mutate ONLY the files in your task's file map" was a bullet in the executor charter, and a rule a model must remember is a rule that gets broken quietly. Plugin agents cannot carry frontmatter hooks, so the enforcement point is the plugin's own `PreToolUse` entry on `Write|Edit|MultiEdit|NotebookEdit`, keyed on the active agent MAR-528's `SubagentStart` records. The coordinator declares each executor task's map with **`acs.py filemap set --iteration <n> --task <k> --file …`** — additive per task, so declaring task 2 never erases task 1 — and **`acs.py filemap show`** prints the declaration and the union in force. A write outside it is denied with the executor's own escape hatch: return `needs_input` naming the file, so the coordinator adjusts the map. The charter's four-sentence rule is now one. **It fails open wherever the answer is not clearly "outside the map"**: not an acs partition, no executor active (a planner, a verifier and the coordinator all legitimately write outside any task's map), no map declared (a TRIVIAL lane runs no planner), a payload with no path — and the ticket partition itself, so the executor's own report is always writable. **Known scope, stated rather than implied:** the check is against the UNION of the iteration's declared tasks, not the one task the running executor was given. Per-task binding is not achievable with what Claude Code provides — neither `SubagentStart` nor `PreToolUse` carries a task index, and parallel executors of one `agent_type` run at once — so the union enforces the property that actually goes wrong (an executor wandering outside the plan) while disjointness *between* tasks stays the coordinator's parallel-vs-sequential decision. **Migration:** none, but note that a coordinator that never calls `filemap set` gets no enforcement; `/acs:code`'s Execute step now declares the map before dispatching each executor.
- **`/acs:setup` is a conversation over a wizard** (MAR-526, last child of epic MAR-501/E1). The skill was **1,003 lines**, most of them a recipe: four shell blocks to add one `.gitignore` line, a heredoc to write a JSON dict, three near-identical "copy the workflow, chmod it" blocks, and a Python heredoc to upsert a managed `CLAUDE.md` block — none of it conversation, all of it re-derived on every run. **`acs.py setup detect`** now returns everything the conversation needs before it asks anything (which settings exist and in which scope, the resolved workspace, the ignore state, a broad rule swallowing files CI must read, the toolchain, plausible test commands, which optional installs are already present) and writes nothing. **`acs.py setup apply --answers FILE`** performs everything it decided at once: the settings split across scopes, both ignore layers, the workspace create-and-probe, the CI copies, the `CLAUDE.md` managed block and the status-line settings. **Idempotence is the contract, not a nicety** — every write is a read-update-write merge (unknown keys preserved, nested objects merged rather than replaced), every ignore entry is added only when `git check-ignore` says it is missing, and the result splits into `changed` vs `unchanged`, so a re-run is *visibly* a no-op rather than silently one. `warnings` carries what setup must relay but must not fix — a conflicting `!.acs/` negation is the user's configuration to decide — and `--dry-run` reports without writing. **The skill is 248 lines and handles conversation only.** The ticket asked for ≤200; the remainder is ~90 lines of conversation pinned by six earlier tickets' acceptance criteria (MAR-89's models offer, MAR-112/113/117/118's doc paths, MAR-114's suites and the `e2e` → `suites.e2e` migration offer, MAR-125's branch-protection rules) plus the normative completion report, and cutting to 200 would mean deleting things a user is told. The number is pinned by a test so it is a decision on the record rather than drift. Two bugs found while building it and fixed: `git check-ignore` must be probed with the trailing slash (a directory-only rule does not match a bare path that does not yet exist, so the old probe would warn about a rule that is fine), and the workspace must be resolved as `validate_settings` resolves it, since `require_workspace=False` returns the raw key and is `None` on the common in-repo-default path. **Migration:** none — no settings key, schema or artifact change; two prose-conformance modules (MAR-4's state root, MAR-125's e2e gate) were re-pointed at the wizard, each keeping its original acceptance criterion.

- **The gate-bearing result fields are computed, not read** (MAR-523, eighth child of epic MAR-501/E1, completing the derived-state pair with MAR-527). `run_post` trusted `states.verifier_passed`, `states.tests.*`, `states.pr` and `states.review.iterations` verbatim from a result document the **coordinator** wrote — so the `/acs:create-pr` gate checked whether a model had written `true`, not whether a verifier had passed, and the metrics ledger recorded whatever number the prose carried. Each now has a recorded source: `verifier_passed` from the verifier's `verdict.json` for the highest iteration (whose own `passed` is derived from its findings); `tests` from the **last** iteration's `iter-<n>-execute*.json` reports, which record the command and its outcome, with `coverage_target` from `settings.test_coverage_percent` — a setting, so never anyone's claim; `pr` from `gh pr list --head <branch>`; `review.iterations` from the verify artifacts on disk. **The computed value wins**, and a disagreement is recorded rather than silently resolved: `runs[-1].derived_states` carries the values, a one-line provenance for every key considered — including the ones it declined to compute and why — and the supplied-vs-derived pairs it overrode, which also go to stderr. A derivation that **cannot** run leaves the coordinator's value rather than inventing one; `verifier_passed` is the single exception, because it answers "may the next step run" and the safe answer with no evidence is no. **⚠️ MIGRATION:** a `/acs:code` run whose verifier wrote no `verdict.json` now derives `verifier_passed: false` and **cannot open the `/acs:create-pr` gate**, which is the point of the ticket — but it also means a ticket already past `/acs:code` when this lands must re-run `/acs:code` (its verifier now writes the verdict) before `/acs:create-pr` will open. `verifier_passed` is derived for `code` only, so no other skill's post hook starts failing over a verdict it never writes.
- **Every shipped module is under 800 lines, and a test says so** (MAR-531 / #507, ninth child of epic MAR-501/E1). E1's success criterion "every module under `acs/` is below 800 lines" was a sentence on the epic, and a sentence is not a check: `metrics_render.py` (1682), `metrics_aggregate.py` (1288) and `release_notes.py` (821) were over it and named in no child, so on a plugin-wide reading E1 would have closed with its own criterion unmet. **The scope is decided plugin-wide** (recorded on #417): `plugins/acs/` is the plugin root and those three live under it; reading the criterion as covering only the package MAR-522 created would make it true by construction and say nothing about the plugin's maintainability. Each module is split along the seams the ticket names, into **sibling modules rather than packages**, so `python3 …/metrics_render.py` keeps working for the three SKILL.md files that invoke these by path: `metrics_render` → `_common` / `_terminal` / `_html` / `_panels` / `_tables`; `metrics_aggregate` → `_common` / `_panels` / `_usage` / `_rows`; `release_notes` → `_config` / `_git` / `_tickets`. Each entry point re-exports its **whole** pre-split surface, private helpers included, because the golden tests reach them by name — 94, 45 and 63 names respectively, all still resolving. **No behavior change**, verified rather than asserted: the pre-split modules were imported alongside the new ones and every renderer's output compared byte-for-byte on the full fixture, the empty, no-data and degraded shapes included. `tests/acs/test_module_line_budget.py` now enforces the budget over every shipped module, so the criterion cannot rot back into prose. **Migration:** none — no command, flag, output or JSON contract changed.
- **`/acs:docs-sync` names the constraints its executor and verifier read,
  and the vocabulary carries them.** The first docs-sync run against the
  typed vocabulary (ADR-0093) briefed its executor with
  `<constraint name="checkout_root">` and `contracts_path` — the two
  placeholders the charters read that no vocabulary name spelled — plus an
  invented `commit_message_format`; the validator refused the task, and the
  coordinator abandoned the loop. `checkout_root` and `contracts_path` are
  now `constraintName` members (the latter alongside every other `*_path`
  setting), and the skill's "Inputs" section lists the constraint block a
  docs-sync `<task>` carries, name by name, so nothing is left to be
  guessed at the coordinator.
- **`/acs:create-ticket` treats a request that delegates the ticket-record
  decisions as its confirmation.** Step 2 is a deliberate human-in-the-loop
  checkpoint and stays one; but a request that says "you decide" already
  answers it, and a headless run that still handed off on "story or task?"
  produced nothing (3 of 3 runs of the 2026-09-14 gate measurement). Such a
  request now records each settled field as a `--source assumption`
  clarification and continues — `docs_only` is never set to `true` this
  way, and a PRD divergence still needs the user.

## [0.4.9] - 2026-09-03

> ### ⚠️ This patch release contains four BREAKING changes
>
> The version increment does not signal them, so read this before updating:
>
> 1. **`/acs:initialize` no longer resolves** — the skill is renamed to `/acs:setup` (MAR-1). Every invocation, alias and doc reference must be updated.
> 2. **Pipeline state moved into the repo** at `.acs/state-machine/` (ADR-0086). An existing external workspace is not read from its old location; `/acs:setup` offers a one-shot `migrate_workspace.py` migration.
> 3. **A post hook now refuses a result document with no `status`** (MAR-515). Any caller relying on the implicit `completed` default must state the status explicitly.
> 4. **`models.overrides.ship` is now a hard error** (MAR-516). `/ship` spawns no subagents of its own — move the override onto the skill that runs the phase.
>
> Upgrading from v0.4.8 is not a drop-in patch upgrade despite the version number.


### Added

- **`pipeline-step.py` — a CLI for skills with no post-hook to record a pipeline step** (MAR-511). `/acs:test` has no post-hook, so without it the skill would have to embed Python in its prose to reach `update_pipeline`, the pattern ADR 0001 exists to prevent. A ticket-scoped `/acs:test --for-ticket <id>` run now records its own `steps.test` outcome, which is what opens `/acs:docs-sync`'s gate — the remedy that gate's own error message names, and which nothing could previously satisfy. `--only-if-present` keeps a direct, user-initiated run from newly creating the gate it was run to open. `--ticket` and `--skill` are validated against `pipeline-state.schema.json`'s own id pattern and step enum before the partition is resolved, since `--ticket` becomes a path segment. **Migration:** none — new script, additive step field.

- **`update_pipeline` gains an `extra` channel for step fields it does not own** (MAR-510). `extra={"<key>": <value>}` merges a caller field onto the step entry and `extra={"<key>": None}` removes it, while the fields the entry owns (`status`, `started_at`, `ended_at`, `summary`) stay unwritable through it. `/acs:ship` uses it for the `fix_loops` counter on the post-code test gate — previously the skill claimed no library change was needed because `update_pipeline` "already writes an arbitrary-shape step dict", which it did not. `/acs:ship` also now RESETS the counter when the step is re-entered after a failed cap; without that a resumed run re-read the capped value and stopped on its first failure, so it could never make progress. **Migration:** none — additive parameter, additive step field already allowed by `pipeline-state.schema.json`.

- **BREAKING: the `models` settings block is validated fail-closed at config time** (MAR-516). `validate_models` (`acs_lib.py`) now rejects an unknown `effort` value (the closed set is `low`, `medium`, `high`, `xhigh`, `max`, `inherit`), a non-object `models.overrides`, an unknown override role, and an unknown override skill. The allowed override-skill set is DERIVED from `HOOKED_SKILLS` (`MODEL_OVERRIDE_SKILLS`) rather than hand-listed, and the `models.overrides.propertyNames.enum` in `settings.schema.json` is pinned to that same list by a drift test. Validation runs from `build_context`, so it fires on every hooked skill run instead of failing late at subagent-spawn time. **Migration:** `models.overrides.ship` was schema-valid before this change and is now a hard error — `/ship` spawns no subagents of its own, so move any such override onto the skill that actually runs the phase (`code`, for example). Eight skills that were missing from the schema enum are now accepted.

- **API-duration sampling, apportionment, and dashboard surfacing for `/acs:usage`** (MAR-6 + MAR-7, epic MAR-2 Seam B1/B2). MAR-6 widens the existing cost-sampling/allocation mechanism (ADR 0082 §4) to a second, independently-tracked quantity, `total_api_duration_ms`: `record_cost_sample` now probes `total_api_duration_ms` via the new `_extract_api_duration` (a structural mirror of `_extract_total_cost`) and writes it alongside `total_cost_usd` in the same sample record — a sample is now written when EITHER quantity is found; the shared `<ckid>-cost-cursor.json` widens to `{ts, total_cost_usd, total_api_duration_ms}` and `allocate_cost` advances it once, in one write, for both quantities; `_apportion_duration` (`cost_sampler.py`) apportions duration across `role_usage` by the identical token-share mechanism as cost, with a coupled-degradation rule — a missing/non-numeric duration on either cursor edge degrades only duration to `"unavailable"` (`api_duration_scope = "duration_unavailable_on_cursor"`), cost unaffected; a cost-reset delta marks BOTH quantities unavailable. Documented as an append-only "Amendment — MAR-6" section on ADR 0082 (Context/Decision/Consequences unedited). MAR-7 makes the now-measured figures observable: `metrics_aggregate._accumulate_burn` widens to a 3-tuple (adds a per-skill raw duration accumulator, `ticket_skills`, zero extra file reads), feeding two additive widenings — panel 3 gains `step_api_duration`/`step_order` per-ticket sibling keys (`steps` itself unchanged), and `usage_by_ticket` gains ticket-scope `api_duration_ms`/`api_duration_basis` plus a `skills[]` array (`_finalize_skill_bucket`) with independent per-run detail; `usage_summary` gains `total_api_duration_ms` and its two per-ticket/per-PR averages. `metrics_render` renders panel 3's new per-skill sub-rows (step span + API duration + basis, one line per `step_order` entry) and `usage_by_ticket`'s new ticket-scope header line plus `skills[]` table (`_term_skill_table`/`_html_skill_table`), via a new `_humanize_ms` wrapper that delegates to `_humanize_seconds`; a `step_api_duration` cell renders the literal `UNAVAILABLE` marker uniformly whether that skill's entry is structurally absent (e.g. the unhooked `test` pipeline step) or present with its own `basis == "unavailable"` (D6), and a `usage_by_ticket.skills[]` row is emitted for any skill with run entries at all — never suppressed to an empty list just because duration was never measured, only a skill with zero run entries anywhere is genuinely absent. **Migration:** none — every new field is additive on already-open state files and freshly computed at aggregation/render time; no settings key, schema, state-file shape, or artifact rename.
- **Percentage (token-share/cost-share) breakdown for `/acs:usage`** (MAR-4, epic MAR-2 Seam C, #389). `metrics_aggregate._apply_panel6_shares` computes each panel-6 role bucket's repo-scope `token_share_pct`/`cost_share_pct` once, post-loop, from the totals panel 6 already sums; `metrics_render` gains matching "token %"/"cost %" columns on both terminal and HTML views, plus a new `UNAVAILABLE` render-layer constant shown on a cost-share cell with no measured cost (distinct from the pre-existing `cost_basis` `"unavailable"` enum value — a different, run-level fact). `/acs:usage` also renders a new "Usage by ticket" panel (`_usage_by_ticket_panel`/`_finalize_role_ticket_bucket`) — input/output/cache-write/cache-read tokens, cost, and token-share/cost-share percentage per role, scoped to that ticket's own totals (a different denominator than panel 6's repo-scope shares, not a conflicting figure). **Migration:** none — percentages are computed fresh at aggregation time and never persisted to any state file; no settings key, schema, state-file shape, or artifact rename.
- **`/acs:initialize`'s two-layer gitignore retrofit for the in-repo state root, plus a new one-shot `migrate_workspace.py` migrator** (ADR-0086). Alongside the existing `settings.local.json` retrofit, `/acs:initialize` now also ignores `.acs/state-machine/` two ways — a tracked `.gitignore` entry AND an idempotent append to `<git-common-dir>/info/exclude` — then asserts the combined result with `git check-ignore -v` and warns (never silently proceeds) when the ignore is not actually in effect, or when a broad `.acs/` rule would also hide `.acs/settings.json`/`.acs/ci/*` from CI. A new `migrate_workspace.py --from <old-workspace-root> --to <new-state-root> --repo-root <main-checkout-root> [--dry-run]` script offers a user-confirmed, one-shot migration of an existing external workspace into the new in-repo state root — preflight-aborting on any live `.lock` or an `in_progress` last run anywhere under the old partition tree, copy-then-verify-then-remove semantics, safe to re-run if interrupted. **Migration:** none — opt-in, offered interactively by `/acs:initialize` only when an external workspace is detected for the repo; declining leaves the old workspace and `workspace_path` untouched.

### Changed

- **`gh` is now classified as acs's only GitHub transport; every in-scope `gh` call site across create-ticket/create-pr/merge-pr is disposed critical, critical-per-ticket/soft-per-batch, or non-critical, and merge-pr's post-merge tracker sync gains a failure rule for the first time** (MAR-403, epic MAR-401 Seam A). A **critical** operation — `gh pr create`/`gh pr edit`, `gh issue view` on import, `gh pr merge` at both the ticketed and exempt-mode sites, and every gate-input read whose failure leaves a readiness gate unevaluable (`gh pr list`, `gh repo view --json defaultBranchRef`, merge-pr's resume/readiness/BEHIND-carve-out reads) — now surfaces gh's stderr verbatim plus one canonical `acs_lib.gh_failure_hint()` hint and stops the run, with no silent fallback to any other transport. `create-ticket/SKILL.md`'s Step 5 `gh issue create` tracker-sync call is a distinct **critical (per ticket), soft (per batch)** disposition: a failed create for one ticket is an error-severity finding naming that ticket's id + error + the canonical hint, `replayable: false`, but the batch is never aborted — the loop continues to the next ticket, and only that one ticket's `external` stays null. A **non-critical** operation (labels, assignee, milestone, Projects v2 item-add/field-edit, CODEOWNERS reviewer request, the PR back-reference comment, the `gh run list` CI diagnostic read) degrades to one info finding plus a replayable `gh` command block and the run continues. **Behaviour change**: widening "critical" to gate-input reads means a failed `merge-pr` readiness read now stops a run that could previously have degraded — an unevaluable gate is never a passed gate. merge-pr's `### Step 2 — Cleanup` tracker sync gains a new **loud-but-non-reverting** rule: a post-merge `gh issue close`/Projects Status→Done failure is never grounds to revert or re-attempt the merge — it is reported loudly, names the outstanding sync, and the run still finishes `merged: true`. The now-superseded `### GitHub MCP fallback (no gh CLI)` section (`create-pr/SKILL.md`, MAR-307) is removed outright — no acs skill or agent offers or implies a second GitHub transport (clarification C-6). Recorded as ADR-0088. **Migration:** none — no settings key, schema, state-file shape, or artifact rename; the canonical hint constants (`GH_ACCESS_DENIED_MARKER`/`GH_ACCESS_HINT`/`GH_GENERIC_HINT`/`gh_failure_hint()`) are new, pure additions to `acs_lib.py`.
- **`allocate_ticket_id` gains a fail-closed reconciliation gate for fresh/unreconciled workspace partitions** (MAR-402, epic MAR-401 Seam B). Inside its existing O_EXCL critical section, the first allocation for a `(repo_id, prefix)` partition with neither a `next` counter nor `reconciled: true` now refuses with exit code 2 and a ranked, bounded, network-free local-evidence proposal — committed-files grep, then git commit subjects+bodies, then branch names, each capped at 400 commits/refs, 10s per subprocess, degrading to "no local evidence" on timeout — instead of silently restarting the sequence at 1. A new `--seed-next <n>` flag on both `new-ticket.py` and `skill-start.py --allocate` confirms the proposal or repairs a wrong/stuck reconciliation: it mints `<PREFIX>-n`, and writes `next=n+1`, `reconciled: true`, `seed_source: "explicit-user"`, and `seeded_at` to `counters.json`. `counters.schema.json` gains these three additive optional fields; `observed_max` is surfaced only in the refusal message for a human to read and is deliberately never persisted. Recorded as ADR-0087. **Migration:** none — an already-populated `counters.json` (every existing repo, and any workspace moved by `migrate_workspace.py`) is treated as already reconciled: no prompt, no scan, no new keys.
- **`/acs:setup` and `/acs:merge-pr` explain why their approval rules differ** (MAR-513). The branch protection `/acs:setup` offers (`required_approving_review_count: 0`) makes a PR mandatory without forcing a review, while `/acs:merge-pr` requires an APPROVED review for every merge it performs (**ADR-0028** mitigation m6, unconditional with no settings kill-switch). Both skills now say so, scope the requirement to today rather than asserting it as permanent, and name PRD **G26** — narrowing m6 to agent invocations — as the tracked resolution. They also name the solo-maintainer consequence instead of presenting the workaround as design: GitHub forbids self-approval, so the skill can never merge there, and an out-of-band UI merge strands the ticket at `in_review` (never archived, no tracker Status→Done transition, metrics never bumped). **Migration:** none — documentation only; no readiness dimension, gate, or default changed, and no unreviewed merge path added.
- **BREAKING: a post hook refuses a result document with no `status`** (MAR-515). `post-<skill>.py` previously defaulted an absent or status-less result to `completed`, finalizing the run and opening the next gate on nothing at all. It now exits 1, and `finalize_run` raises rather than defaulting at the point of persistence — so an in-process caller cannot bypass it either. An invocation passing `--result-file` at an empty file now names that path in the error instead of reporting a generic "no result document". **Migration:** any caller relying on the implicit `completed` default must state the status explicitly (`--status`, or a `status` field in the result document); every in-repo caller already does.
- **The per-role model recommendation moves to one constant** (MAR-517). `acs_lib.RECOMMENDED_MODELS` is the single source for the ids `/acs:setup` offers; `.acs/settings.json` and the setup prose are both asserted against it, so a new model generation is a change to the constant, those settings and that prose — never a test edit. Nothing in the runtime reads it: the recommendation is a product fact the tests enforce, not an input to gate or spawn behaviour. **Migration:** none — no settings key, schema, or state-file change.
- **`/acs:create-architecture`'s, `/acs:create-design`'s, and `/acs:create-requirements`'s reflection loops each drop the per-iteration re-plan and become execute → verify, completing the plan-once migration across all twelve triad-keeping skills** (ADR-0084). The planner now runs exactly once per run, before the loop, for each of these three skills — exactly one `<skill>-planner` subagent is spawned across the whole run, however many iterations it uses, with no intervening planner spawn on later iterations. On iteration 2+, verifier findings route straight to the executor's `<task>` `<context>`, and the executor authors the remediation (the create-design and create-requirements executors already accepted iteration 2+ findings via `<context>` — only their planners and coordinators changed; create-architecture's executor gains the same `<context>`-driven fix step). The cap is **unchanged at 3** in every lane but now counts execute+verify rounds rather than plan+execute+verify triads. The resume path for all three never spawns a second planner either. The three verifiers' independent-corroboration behavior (fresh re-derivation from the doc set / codebase / PRD, never trusting the planner's or executor's claims) is **unchanged** by this change. **Migration:** none — no settings key, schema, state-file shape, or artifact-path change.
- **`workspace_path` becomes optional; the acs plugin workspace root now defaults in-repo** (ADR-0086, supersedes ADR-0003). When unset, the state root resolves to `<main-checkout>/.acs/state-machine` — gitignored, anchored via `git rev-parse --git-common-dir` so every linked worktree of a repo resolves to the same physical tree — hard-failing with a `GateError` on bare-repo/submodule layouts that cannot resolve a normal main-checkout root, where an explicit `workspace_path` override remains the escape hatch. `validate_settings()`'s pre-existing outside-the-repo rejection is inverted: an explicit override may now point anywhere the user chooses. **Migration:** none forced — every consumer repo already running acs has an explicit `workspace_path` set from a prior required `/acs:setup` and is unaffected until it re-runs `/acs:setup` and either accepts the new default or invokes the migrator.
- **BREAKING: `/acs:initialize` no longer resolves — the skill is renamed to `/acs:setup`** (MAR-1). The skill directory (`plugins/acs/skills/{initialize => setup}/SKILL.md`), `acs_lib.UNHOOKED_SKILLS` (`acs_lib.py:45`), `acs_lib.ATTRIBUTION_SKILL_MAP` (`acs_lib.py:60`), and the `skillName` enum in `plugins/acs/schemas/acs-messages.xsd:37`, `plugins/acs/schemas/skill-state.schema.json:9`, `plugins/acs/schemas/clarifications.schema.json:17`, and `validate_xml.SKILLS` (`plugins/acs/hooks/scripts/validate_xml.py:79`) all move together. `ATTRIBUTION_SKILL_MAP` flattens to `{"init": "setup", "initialize": "setup"}` rather than chaining onto the existing `"init": "initialize"` entry — `usage_reader._normalize_skill`'s single, non-chained `.get()` (`usage_reader.py:74`) would otherwise resolve a historical `acs:init` attribution to `"initialize"`, a name no longer present in `HOOKED_SKILLS + UNHOOKED_SKILLS`, silently misattributing those historical usage samples; the flat form maps both historical names directly to the current skill. No alias, shim, or redirect ships — this is deliberate, exactly as `/acs:init` → `/acs:initialize` was below (MAR-184): `setup` (like its predecessor `initialize`) is unhooked and writes no per-ticket state file (`initialize-state.json`/`init-state.json` count across the workspace, freshly measured: **0**), so removing the old name outright is non-regressive. After `claude plugin update`, run `/acs:setup`; existing `.acs/settings.json` and workspace state are unaffected — nothing keys off the skill name.

### Fixed

- **The repo-wide skill-name sweep no longer scans git-ignored paths** (MAR-570). `tests/acs/test_setup_skill_reference_sweep.py` enumerated the tree with a raw `os.walk`, pruning only `.git`, `node_modules`, `__pycache__` and `.claude`. Everything else git ignores was swept as if it were repo source — including `.acs/state-machine/`, which ADR-0086 made the in-repo default workspace, so a consumer's own ticket partitions were scanned: a retired skill-name token written in an ordinary ticket note failed the suite with nothing wrong in the repository. Enumeration now comes from `git ls-files --cached --others --exclude-standard` (tracked plus untracked-but-not-ignored, so a brand-new unstaged source file is still covered), with the raw walk kept as a fallback for a checkout git cannot enumerate. The change is subtractive: on this repo it drops 5421 ignored files from a 5967-file sweep and adds none. **Migration:** none — test-only; the historical allowlist and the line-scoped 2026-08-13 ledger carve-out are unchanged.

- **Stale facts in the prose the model reads at runtime** (MAR-519). Eight verifier agents cited dimension counts their own dimension lists no longer matched, so a model copying the example reports a wrong number. Fifteen skills carried `tokens`/`cost_usd` in their `result.json` examples, which `finalize_run` has measured and silently ignored since ADR 0082. The completion report's iterations metric was wrong twice over: skills that run no reflection loop printed a fraction of a loop they never ran, and `<cap>` is a constant 3 for eleven of the twelve triad-keeping skills — only `/acs:code` derives it from the lane. Label substitutions in the skills now match INTERNALS, which states both rules by property rather than by an enumeration that drifts. **Migration:** none — prose only, no executable change.

- **Removed the dead Codex adapter** (MAR-518). `codex_adapter.py` was an 88-line argparse stub with no caller: the MAR-5 PR that would have wired it was rejected because Codex CLI has no `Skill` hook matcher and no `SessionEnd` event, so it shipped unreferenced for six releases, kept alive only by five tests of its own argument parsing. Its test module goes with it, and a new regression guard asserts the deletion — nothing in the suite failed while it sat unused, and nothing would have failed if it came back. The runtime-coupling inventory keeps the seam analysis as the basis for any future adapter, with its MAR-5 rows marked superseded. **Migration:** none — the module had no consumer, no CLI entry point in `hooks.json`, and no settings key.

- **The shipped pipeline step lists match the order the code actually runs** (MAR-512). `CLAUDE.md`, the `CLAUDE.acs.md` template, both READMEs and `/acs:setup`'s closing summary described a `create-ticket → create-spec → code → create-pr` walk: `create-spec` was deleted by ADR 0066, and both `docs-sync` and the conditional `test` step were missing. `test` is a real step — `PIPELINE_STEP_ORDER` places it between `code` and `docs-sync`, and `gate_docs_sync` reads `steps.test` — so a list omitting it misdescribes the gate a user will hit. The living requirements (`workflow.md`, `skills.md`) carried the same gap and are corrected with them. **Migration:** none — documentation only.

- **`--allocate` no longer mints a second ticket for work that already has one, nor adopts another run's** (MAR-509). `skill-start.py --allocate` reuses an existing partition when the run is RESUMING one, so `/acs:ship` re-invoking an interrupted `create-ticket` no longer creates a duplicate. Reuse is deliberately narrow, because the failure mode is data integrity: only `--ticket`, or an `--args` value that IS a ticket id, counts. Free text that merely CITES a live id ("follow-up to SHOP-1: ...") mints a new ticket as before — `create-ticket` is invoked with the user's prompt verbatim, and adopting a cited id would overwrite active work. Args-derived reuse is scoped to `/acs:create-ticket`; the six product-level skills route resume through `--ticket`, so it bought them nothing while letting a leg adopt a delivery ticket. The session pointer and branch name are never consulted here, preserving ADR 0085 fan-out isolation. **Migration:** none.

- **The gate dispatcher fails closed** (MAR-514). `dispatch.py` ran each gate in a subprocess with `timeout=25` but never caught `subprocess.TimeoutExpired`: a hung gate raised, the dispatcher exited 1, and Claude Code treats anything other than exit 2 as "not blocked" — so the skill ran. The gate now runs in-process under a bounded alarm. The bound is raised as a `BaseException` subclass, not `TimeoutError`: `TimeoutError` subclasses `OSError`, so a gate hanging inside a git call had its own alarm swallowed by `acs_lib._git`'s handler and ran on unbounded, returning 0. A second hard alarm exits the process if the first is absorbed anyway, and `SystemExit`/`KeyboardInterrupt` inside a gate now also exit 2. ADR 0002 is amended append-only: the dispatcher no longer routes to `pre-<skill>.py`. **Migration:** none — the 15 `pre-*.py` forwarders remain on disk (now unreachable; `hooks.json` registers only `dispatch.py`) and are removed with MAR-521.

- **`parse_iso` accepts the timestamp forms Claude Code actually writes, without varying by interpreter** (MAR-520). Fractional seconds of any precision and explicit `Z` / `±HH:MM` / `±HHMM` offsets now parse, so transcript records carrying them are counted instead of silently dropped from token and cost totals. Parsing goes through an explicit regex plus `strptime` rather than `datetime.fromisoformat`, whose acceptance set CPython 3.11 widened — delegating to it accepted records on 3.12 that it dropped on 3.9, the CI floor, which is the same silent-drop the fix exists to remove. A **bare date still returns `None`** per ADR 0020: the panel-7 lead/cycle callers read that as "no data" and degrade, where a midnight-anchored value would render as measured. The space-separated and basic (`20260620T090000Z`) forms are rejected rather than accepted as a side effect. **Migration:** none — no settings key, schema, or state-file change; previously-rejected records simply start counting.

- **Merged-ticket enumeration for `/acs:release` no longer reports zero when PRs were merged without `/acs:merge-pr`** (MAR-306). `enumerate_merged_tickets` reads `archive/` first, then the new `enumerate_git_log_tickets` recovers ids from `base_branch` commit subjects since the boundary tag; archive entries always win on a duplicate id, and a non-zero `git` exit degrades to `[]` rather than raising. Additive surface: a new optional `--ticket-prefix` on `draft`/`bump` (passed by `/acs:release` as `settings.ticket_prefix`), and a new `tickets[].source` (`"archive"`/`"git-log"`) on `draft`'s JSON. Known limits: tracker-ref-only subjects (`[#399] …`) and shallow clones still under-count, and git-log entries carry no `parent`/`docs_only` — see `docs/operations/release-runbook.md`'s "Accepted limitations of the git-log fallback". **Migration:** none — additive flag and additive output field; archive-only behaviour is byte-identical when no ticket-ref subjects exist (pinned by `test_archive_only_enumeration_is_byte_identical_when_history_has_no_ticket_refs`).
- **Panel 6's repo-scope `cost_share_pct` no longer fabricates `0.0%` for a role that was never charged** (MAR-400, #399). `metrics_aggregate._empty_panel6_bucket` gains a `cost_seen` flag, set only inside `_accumulate_burn`'s `if _is_number(cost)` branch — mirroring the `_empty_model_bucket`/`_finalize_model_bucket` pattern already used for `usage_by_model` — and `_apply_panel6_shares` now returns `cost_share_pct: None` for a bucket that never received a numeric `cost_usd`, so `/acs:usage` renders the `UNAVAILABLE` marker ("unavailable") rather than a real-looking `0.0%`. A role genuinely charged exactly $0 keeps `cost_seen: True` and still renders `0.0%`, so the two cases stay distinguishable. This closes the "unknown value rendered as a valid known value" gap on the MAR-4 percentage-breakdown feature above, per ADR 0082's "never fabricated, never zero-padded" rule, and makes the already-documented behaviour in `docs/operations/observability.md` ("A bucket with no measured cost renders **"unavailable"** for cost %") actually hold at repo scope. `token_share_pct` and the ticket-scope `usage_by_ticket` shares are unchanged. **Migration:** none — panel 6 is computed fresh at aggregation time and never persisted to any state file; `cost_seen` is an additive key on the emitted bucket, read by no renderer and constrained by no schema.

## [0.4.8] - 2026-08-26

### Added

- **Per-model token/cost breakdown for `/acs:usage`** (MAR-3, epic MAR-2 Seam A, #388). `usage_reader.read_transcript_usage` now buckets token usage by model into a new `model_usage` list, parallel to the existing `role_usage` list (D1.1 Option B — `role_usage`'s shape is completely unchanged). `cost_sampler.allocate_cost` apportions the same session-window cost delta across `model_usage` by token share with NO unattributed-token exclusion (D1.2 Option A) — its cost total can therefore exceed `role_usage`'s attributed-only total by `excluded_cost_usd`, a documented reconciliation identity, not a bug. `/acs:usage` renders a new "Usage by model" panel (input/output/cache-write/cache-read tokens and cost per model), at both repo and per-ticket scope. **Migration:** none — `model_usage` is additive on the run entry (`skill-state.schema.json`, outside the closed `tokens` object per F10); a legacy pre-MAR-3 run entry simply lacks it and renders "no data" on the new panel.
- **New optional `evals.forge_repo` settings key + `ACS_FORGE_REPO` override** (MAR-67), read only by `evals/<plugin>/` — never by the hook layer, so no consumer behavior changes and no migration is needed. Names the dedicated, `NEVER-PRODUCTION`, org-owned GitHub repo the forge-tier eval harness (`ForgeSandbox`, `evals/acs/harness.py`) runs the real delivery pipeline against, guarded by three independent, no-override-escape-hatch checks: the target's name must match `^acs-eval(-[a-z0-9][a-z0-9-]*)?$` (`plugins/acs/schemas/settings.schema.json`), it must not be this repo's own remote, and its checkout must contain a committed `.acs-eval-target` marker file.
- **`/acs:create-ticket <epic-id> --fan-out`** (MAR-78, #363): a second invocation mode of `/acs:create-ticket` that mints an already-created, already-designed epic's children only — Steps 1-3 are not re-run. Reuses Step 2's confirmation gate: the proposed breakdown is derived from the epic's `design.md` slice/seam content when an approved design exists, and is presented and user-confirmed before any child is minted. When no approved design exists yet, the mode surfaces that precondition and asks the user how to proceed — it neither proceeds silently nor hard-refuses.
- **Coordinator plan approval: `plan-approval.json` + `states.plan_approved`** (MAR-73, slice 3 of MAR-69, #358). A new deterministic `acs_lib.plan_approval_eligible` pure function computes plan-approval eligibility from the plan artifact's own content plus `settings.test_coverage_percent` (never an LLM self-assertion); the new `plan-approval.py` hook script is the sole writer of `<partition>/phases/code/plan-approval.json`, recording the predicate's inputs/checks/failures plus the approved plan's sha256, and mirrors the verdict into `code-state.json`'s `states.plan_approved`. STANDARD/COMPLEX only, written at most once per approved plan digest (idempotent on resume). Nothing gates on it yet — that's slice 4. Migration: none — no settings key, no schema change, no state-file shape change, no artifact rename.
- **`code-verifier` gains dimensions 15 and 16; the plan-revocation escape hatch lands; ADR 0073 amends ADR-0004** (MAR-74, slice 4 of MAR-69, #359). `code-verifier` gains dimension 15 **"Plan conformance"** (blocking when active / N/A otherwise; activation computed by the verifier from `plan-approval.json` — `eligible`, `plan_path == phases/code/plan.md`, digest match; judged against the approved `## Executor tasks & file map` + Approach; strictly subordinate to dimension 1, which stays the loop's fixed point) and dimension 16 **"Approval-audit"** (blocking, every lane; re-runs `recommend_stakes` over `git diff --name-only`); the lens table gains 16 → lens B and 15 → lens C; light verify now 15 base dimensions, full verify 16. The **plan-revocation escape hatch** (`plan-superseded-<k>.md`, copy-never-move, boundary-gated, `clarify.py`-confirmed) moves from reserved to real. **ADR 0073** amends ADR-0004's verifier-anchoring clause append-only (ADR-0004 itself unedited). Nothing new gates — `/create-pr` stays `verifier_passed`. Migration: none (no settings key, no schema change, no state-file shape change).

### Changed

- **The MAR-70 read-both resume-only compat fallback for `/acs:code`'s plan artifact is retired** (MAR-73, slice 3 of MAR-69, #358). `plan.md` is now unconditionally the only name `/acs:code` (and its downstream consumers, `/acs:test --for-ticket` and `plan-approval.py`) ever reads or writes for the plan artifact, on every lane, on every run, including resume — the fallback to the highest-numbered `<partition>/phases/code/iter-*-plan.md` when `plan.md` was absent is gone. **Migration:** none for tickets that already completed the MAR-70 rename. A ticket that never completed its MAR-70-era `iter-<n>-plan.md` → `plan.md` transition can no longer resume via the old fallback; this is the accepted, explicit consequence of retiring it.
- **Behaviour change: an epic's own `/acs:create-ticket` run no longer fans out children** (MAR-78, #363). It now completes with `children: []`; fan-out is deferred to the new `--fan-out` mode above, run after `/acs:create-design`. Also: the tracker-sync set (Step 5) now excludes any ticket whose `external` is already non-null, so a `--fan-out` (or split/restructure) run never re-creates the already-synced epic's remote issue as a duplicate; and the split/restructure mode's child minting is explicitly routed back through Step 4.
- **`derive_lane`'s `needs_design` floor (Rule 4) is removed; `needs_design` is now epic-only** (MAR-76). `derive_lane(size, stakes, needs_design, ticket_type)` no longer floors a `trivial`/`small` non-epic ticket to `STANDARD` just because `needs_design` is `true` — the lane now derives from `size` alone once the `stakes == "high"` floor and the epic → `COMPLEX` override (both unaffected) don't apply. `/acs:create-ticket` no longer offers or confirms `needs_design` for story/task; it stays an always-`true`, stated-not-asked flag for epics only. **Migration:** no data migration and no `ticket.json` rewrite is required — a legacy non-epic ticket carrying `needs_design: true` simply recomputes to a lower lane on its next `derive_lane` call (`plugins/acs/hooks/scripts/acs_lib.py:84-109`, a documented public contract, `docs/architecture/lld/contracts.md:52`).
- **BREAKING: `/acs:init` no longer resolves — the skill is renamed to `/acs:initialize`** (MAR-184). The skill directory (`plugins/acs/skills/{init => initialize}/SKILL.md`), `acs_lib.UNHOOKED_SKILLS` (`acs_lib.py:45`), and the `skillName` enum in `plugins/acs/schemas/acs-messages.xsd:33`, `plugins/acs/schemas/skill-state.schema.json:10`, `plugins/acs/schemas/clarifications.schema.json:18`, and `validate_xml.SKILLS` (`plugins/acs/hooks/scripts/validate_xml.py:79`) all move together. No alias, shim, or redirect ships — this is deliberate, unlike the `/acs:create-spec` deletion (0.4.6, below), whose `create-spec` anchors in `plugins/acs/hooks/**` and `plugins/acs/schemas/**` were retained for backward compatibility: that retention protected live per-ticket state, but `initialize` is unhooked and writes no state file (`init-state.json`/`initialize-state.json` count across the workspace: **0**, versus **78** for `create-spec-state.json`), so removing the old name outright is non-regressive. After `claude plugin update`, run `/acs:initialize`; existing `.acs/settings.json` and workspace state are unaffected — nothing keys off the skill name.
- `/acs:ship` now stops by design after `code` on a full-verify lane, ending `handed_off` with `/acs:ship <ticket-id>` as the resume command; light-verify (cheap-tail) pipelines are unchanged and still complete end-to-end; `ship/SKILL.md` "Full-verify pipeline boundary" (MAR-179, #333).
- `/acs:code <epic-id>` (direct invocation) no longer runs — the `pre-code.py` gate (`gate_code` in `acs_lib.py`) now refuses any ticket with `type == "epic"` and exits 2 with the remediation path `/acs:create-design <id>` (if the epic has no design yet) → `/acs:create-ticket <id> --fan-out` → `/acs:code` on a child. Non-epic tickets, including `size: large` (COMPLEX lane) ones, are unaffected — they proceed, and instead get a **surfaced, non-blocking** breakdown recommendation from `code/SKILL.md`'s Start and escalation steps. `create-design/SKILL.md`'s handoff next-step is now epic-conditional rather than an unconditional `/acs:code <id>` (MAR-75, #360).
- **`/acs:code`'s plan artifact is renamed from `iter-<n>-plan.md` to a single per-ticket `<partition>/phases/code/plan.md`** (MAR-70, slice 1a of MAR-69). The plan phase now runs exactly once per run, before the loop, and writes `plan.md` a single time (see the MAR-71, slice 1b of MAR-69 entry below — it is never renamed, numbered, or rewritten in place). `/acs:test --for-ticket` reads the same path. `phases/code/iter-<n>-plan.xml` message persistence and the `iter-<n>-execute.json` / `iter-<n>-verify.md` artifacts are unaffected. **Migration:** no backfill and no rename of existing files — an in-flight ticket that has only `iter-<n>-plan.md` still resolves via a resume-only fallback to the highest-numbered file, supported for one release (current version `0.4.7`).
- **`/acs:code`'s reflection loop drops the per-iteration re-plan and becomes execute → verify** (MAR-71, slice 1b of MAR-69). The planner now runs exactly once per run, before the loop — exactly one `acs:code-planner` subagent is spawned across the whole run, however many iterations it uses. On iteration 2+, verifier findings route straight to the executor's `<context>` with no intervening planner spawn, and the executor authors the remediation. The light=1 / full=3 verify-depth caps are **unchanged in value** but now count execute+verify rounds rather than plan+execute+verify triads. Mid-flight escalation (MAR-57)'s detection point and monotone ceiling are unaffected. **Migration:** none — no settings key, schema, state-file shape, or artifact path changes.
- **`/acs:code` no longer spawns a `code-planner` subagent on TRIVIAL/SMALL** (MAR-72, slice 2 of MAR-69, ADR 0074) — the coordinator authors `<partition>/phases/code/plan.md` itself against the identical artifact contract (same six headings, same five fold section literals, both mandatory verbatim clauses, explicit intake mode); STANDARD/COMPLEX still spawn exactly one planner per run. The lane read is the freshly recomputed `derive_lane(...)`, never cached `ticket.lane` (D-2); mid-flight escalation never retro-spawns a planner (D-3); no `<task phase="plan">` message and no `iter-<n>-plan.xml` snapshot exist on fast lanes (D-4). Verify depth/iteration caps (light 1 / full 3), the verifier-in-every-lane gate, the TDD/coverage gate, and the four plan-dependent verifier dimensions are unchanged (G16 preserved). **Migration: none** — no settings key, schema, state-file shape, or artifact path changes.
- **`/acs:docs-sync`'s reflection loop drops the per-iteration re-plan and becomes execute → verify** (MAR-300). The planner now runs exactly once per run, before the loop — exactly one `acs:docs-sync-planner` subagent is spawned across the whole run, however many iterations it uses (`SKILL.md:93-96`). On iteration 2+, verifier findings route straight to the executor's `<context>` with no intervening planner spawn (`SKILL.md:162-165`). The cap is **unchanged at 3** but now counts execute+verify rounds rather than plan+execute+verify triads (`SKILL.md:98-103`). The resume path never spawns a second planner either (`SKILL.md:60-62`). The verifier's independent re-derivation behaviour is unchanged (`docs-sync-verifier.md` byte-unmodified by this change). **Migration:** none — no settings key, schema, state-file shape, or artifact-path change.
- **`/acs:create-project`'s reflection loop drops the per-iteration re-plan and becomes execute → verify** (MAR-301). The planner now runs exactly once per run, before the loop — exactly one `acs:create-project-planner` subagent is spawned across the whole run, however many iterations it uses (`SKILL.md:95-96`). On iteration 2+, verifier findings route straight to the executor's `<context>` with no intervening planner spawn (`SKILL.md:226-229`). The cap is **unchanged at 3** but now counts execute+verify rounds rather than plan+execute+verify triads (`SKILL.md:98-103`). The resume path never spawns a second planner either (`SKILL.md:63-65`). The verifier's independent build/lint/test/coverage re-run behaviour is unchanged (`create-project-verifier.md` byte-unmodified by this change). **Migration:** none — no settings key, schema, state-file shape, or artifact-path change.
- **`/acs:standardize-project`'s reflection loop drops the per-iteration re-plan and becomes execute → verify, with a frozen iteration-1 allowlist approval gate** (MAR-302, ADR-0079). The planner now runs exactly once per run, before the loop — exactly one `acs:standardize-project-planner` subagent is spawned across the whole run, however many iterations it uses. On iteration 2+, verifier findings route straight to the executor's `<context>` with no intervening planner spawn. The cap is **unchanged at 3** but now counts execute+verify rounds rather than plan+execute+verify triads. The resume path never spawns a second planner either. Unlike MAR-300/MAR-301, `standardize-project-verifier.md` is not byte-unmodified: it gains the Verdict-split section — but the additive-only diff-status enforcement itself (`classify_additive_diff`, `acs_lib.py` unchanged) is untouched, and remains independently re-run every iteration. Two facts unique to this ticket: (1) the Additive-surface allowlist is authored exactly once, by the iteration-1 planner, and is frozen and authoritative for the whole run — the executor's writable surface is monotonically non-increasing across iterations, never widening; (2) a narrow, class-scoped `severity="info"` degradation routes an out-of-frozen-allowlist `plan-conformance` missing-scaffold finding to `recommended_follow_ups` instead of blocking, while `additive-only`/`doc-set-authorship` findings (and dimension 4's "no unplanned extra scaffold file" clause) always remain blocking, fail-closed on any undetermined case. **Migration:** none — no settings key, schema, state-file shape, or artifact-path change.
- **BEHAVIORAL CONTRACT CHANGE: the shared `plan-conformance` verifier dimension across `/acs:create-quality`/`-standards`/`-operations`/`-principles` gains independent citation corroboration** (MAR-303, ADR-0080). A new deterministic, stdlib-only helper, `citation_check.py`, re-opens every `Upstream inventory` citation the planner records and mechanically checks path containment plus a whitespace-normalized verbatim-excerpt match (`--plan <plan.md> --root <name>=<path> [--root …]`; exit 1 on any finding, exit 0 clean, exit 2 on usage error); the verifier's `plan-conformance` dimension runs this floor and then itself judges substantiation for every citation the script resolves. The 4 planners' `Upstream inventory` citation grammar now **mandates** a verbatim quoted excerpt per citation — a behavioral contract change to the planner charters, not merely additive. Every such finding — mechanical or semantic — and a script exit 2 are always `severity="blocking"`; there is **no** `severity="info"` carve-out. The mechanism folds into the existing dimension 4 (no 9th dimension); loop topology and `/acs:create-prd`'s own verifier are **unchanged**. `prd_path` is newly declared as a verify-task constraint on these 4 skills' verify tasks. **Migration:** none — no settings key, schema, state-file shape, or artifact-path change.
- **BEHAVIORAL CONTRACT CHANGE: `/acs:create-prd`'s dimension 7 "Plan conformance" gains independent, three-family corroboration** (MAR-304, ADR-0081, amends ADR-0004 append-only). A new deterministic, stdlib-only script, `prd_conformance_check.py`, imports `citation_check.py`'s `extract_citations`/`resolve_and_check` helpers unchanged (zero bytes of `citation_check.py` modified) to re-check brownfield `Code evidence` citations against the repo; independently re-derives every `answered`/`assumed` `clarifications.json` entry's population and asserts each has a dispositioned reflection anchor in `prd.md`/`roadmap.md` (or a ceiling-judged `N/A: <why>` escape, never silently accepted); and asserts every plan-declared roadmap milestone heading is bidirectionally consistent with the shipped `roadmap.md` — full bidirectional check in greenfield/brownfield, scoped to `--added-heading` values (from `git diff -- <prd_path>`) in amend mode. The verifier's semantic ceiling additionally judges "not contradicted," "substantiates," and "maps to the intended epic" for every finding the script resolves, including every `N/A`. Every such finding — mechanical or semantic — and a script exit 2 are always `severity="blocking"`, mode-conditional only for the code-evidence family (N/A, never a block, in greenfield). The mechanism folds into the existing dimension 7 (no new dimension; all 11 dimensions keep their names/numbers/order); `create-prd-planner.md`'s required-heading list gains three new sections (`## Code evidence`, `## Answer fidelity`, `## Roadmap milestones`) and their grammars; `clarifications.json` and the repo root are newly declared verify-task constraints. `citation_check.py`, its test harness, the 4 MAR-303 sibling skills' mechanism, and loop topology are all **unchanged**. **Migration:** none — no settings key, schema, state-file shape, or artifact-path change.
- **`/acs:create-prd`'s, `/acs:create-quality`'s, `/acs:create-standards`'s, `/acs:create-operations`'s, and `/acs:create-principles`'s reflection loops each drop the per-iteration re-plan and become execute → verify** (MAR-305). The planner now runs exactly once per run, before the loop, for all 5 bootstrap-doc skills — exactly one `<skill>-planner` subagent is spawned across the whole run, however many iterations it uses, with no intervening planner spawn on later iterations. On iteration 2+, verifier findings route straight to the executor's `<context>`, and the executor authors the remediation. The cap is **unchanged at 3** but now counts execute+verify rounds rather than plan+execute+verify triads. The resume path never spawns a second planner either. The 5 verifiers' independent-corroboration mechanism (`citation_check.py`, `prd_conformance_check.py`, and their test harnesses) is **unchanged** by this ticket. **Migration:** none — no settings key, schema, state-file shape, or artifact-path change.

## [0.4.7] - 2026-08-11

### Added

- **Epic: pay down hook-script coverage debt to the repo-wide 90% target (MAR-168, #318).** `plugins/acs/hooks/scripts` measured 62% at kickoff — well under the configured `test_coverage_percent` floor — because the suite drives most hook-script CLIs through `subprocess.run`, which `coverage.py` does not instrument by default. Six children close the gap and then flip this repo's own `Tests & coverage` CI check from diff-scoped to repo-wide enforcement:
  - **MAR-175 (#325 → 886f735)** — the measurement prerequisite: a committed `.coveragerc` (`parallel = true`, absolute `source`/`data_file`, an omit list for the 29 true argument-forwarder shims) plus `COVERAGE_PROCESS_START` wiring and `coverage combine` in `tests.command`. No test or production change — TOTAL jumps from 62% to ~88% purely because measurement becomes correct. Also lands the shared `tests/acs/acs_case.py` fixture every later child builds on.
  - **MAR-169 (#319 → 85bc2ef)**, **MAR-172 (#322 → afb4d48)**, **MAR-177 (#330 → 3ad8026)** — close the genuinely zero-coverage hook-script CLIs (`skill-start.py`, `new-ticket.py`, `codeowners.py`, `clarify.py`, `handoff.py`) to 100%.
  - **MAR-173 (#323 → 8ff6a42)** — closes the largest single residual gap, `acs_lib.py` (54% → 99%), with 91 new tests across settings resolution/validation, partition and lock handling, and the `run_pre`/`run_post` gate paths (lane derivation was already fully covered and needed none). Hook entry points that read `os.getcwd()` are driven exclusively as subprocesses, never in-process, to avoid corrupting the operator's real workspace during the test run itself.
  - **MAR-178 (#331 → 06979c3)** — the epic's last child: raises `statusline.py` and `subagent-statusline.py` (Claude Code's optional status-line renderers) from 84% each to 100%, covering the failure/fallback branches PRD G7's "never crash" contract requires. Also removes 3 lines of proven dead code in `statusline.py`'s `render()` (a `needs_design` branch that could never change its own output), found while writing the tests.
  - **MAR-174 (#324 → 927027e)** — flips `.acs/settings.json`'s `tests.command` from the diff-scoped `diff-cover` gate to the repo-wide `coverage report --fail-under=$ACS_COVERAGE` form now that every sibling child has closed its residual gap. Landed last, by design: the flipped command grades MAR-174's own PR, so the repo-wide ≥90% bar had to already hold on its base. Repo-wide TOTAL after the full epic: **96%** (up from 62% at kickoff).

### Fixed

- **`plugins/acs/schemas/acs-messages.xsd`'s `skillName` enumeration reconciled from 9 stale values to the 24 shipped skills plus a deliberately retained `create-spec` — 25 total (MAR-176, #327 → a00b2c7).** The same set is applied to `skill-state.schema.json` and `clarifications.schema.json`, which carried identical stale copies, and to `validate_xml.py`'s hardcoded `SKILLS` mirror. Concretely, skills such as `docs-sync` could not validate their own `<task>`/`<result>` messages even though their SKILL.md instructs the coordinator to do exactly that. A new bidirectional drift guard (`tests/acs/test_message_schema_skill_enum.py`) now fails on a shipped skill directory with no matching enum value, or an enum value with no matching directory, across all three schemas and the validator mirror.

## [0.4.6] - 2026-08-05

### Removed

- **`/acs:create-spec` is deleted outright** (MAR-156, ADR 0066, #300). Spec authoring folds into `/acs:code`'s plan phase on **every** lane, not just the fast lanes — the skill file, its three agent files, both hook scripts, and its `GATES`/`WORKFLOW_SKILLS` registry entries are gone. The review loop's fixed point moves from the spec set to `ticket.json`'s `acceptance_criteria`/DoD. Legacy partitions minted before the deletion still resolve: the `create-spec` anchors in `plugins/acs/hooks/**` and `plugins/acs/schemas/**` are retained deliberately for backward compatibility.

### Added

- **`/acs:docs-sync`, a new hooked skill** running after `/acs:code` (and `/acs:test` when the gate is active) and before `/acs:create-pr` (MAR-160, #305). It takes over the documentation work `/acs:code`'s execute step previously carried inline: the requirements-classification rubric, `.evidence.md` sidecar routing, and HLD / `lld/flows/` / ADR production.
- **`/acs:test` gains a ticket-scoped `--for-ticket` mode** plus a `/acs:ship` post-code fix-and-re-test loop, gated by e2e presence (MAR-159, ADR 0068, #303).
- **`create-ticket` now validates that acceptance criteria and DoD are substantive** rather than placeholder text (MAR-157, #301).
- **Oversized-ticket split detection has an owner again** (MAR-164, ADR 0069, #311). Two levers: `create-ticket`'s existing upfront PR-size rubric, plus a new **non-blocking** plan-time oversize signal in `code-planner.md` that surfaces through the clarification ledger and never halts a run. On a user "split" answer the `/acs:code` run ends `status="failed"` with a `/acs:create-ticket split <id>` next step.
- **`code-planner.md` gains a bounded ADR-0012 doc-graph-gap check** over the touched area only (edges E1–E4: component, data-model, flow, PRD/roadmap docs), carried on the existing `problems` channel to `/acs:docs-sync` (MAR-164, ADR 0012 third amendment). Explicitly *not* full design-time participation, and explicitly *not* a claim that docs-sync supersedes the design-time step.

### Changed

- **Default models updated to Opus 5; the `coordinator` model role is dropped** (MAR-154, #292).
- **`code-verifier` multi-lens adversarial rigor upgrade** for `verify_depth == "full"` only: four parallel lenses plus a coordinator adversarial merge pass (MAR-158, ADR 0067, #302). Light depth keeps today's single-subagent 13-dimension pass unchanged.
- **`/acs:code` no longer performs in-loop doc-sync**; its execute step's doc-authoring instructions are retired in favour of the new skill, and `code-verifier`'s documentation sub-checks are demoted to advisory — except the MAR-65 product-doc-consistency block, which stays blocking (MAR-162, ADR 0007 second amendment, #307).

### Fixed

- **Stale `/acs:create-spec` references swept repo-wide** across the doc set (MAR-161, #306), `docs/product/prd.md` (MAR-163, #310), and `plugins/acs/{skills,agents}/**` (MAR-164, #311) — the last down to five permanent past-tense provenance lines across three files. `handoff/SKILL.md`'s in-flight scan-order bullet, which named the deleted skill and omitted seven others, now references `acs_lib.HOOKED_SKILLS` instead of restating the list.
- **The stale `create-spec` routing row is out of the eval suite** and its 23→22 case-count cascade reconciled across two test modules and both product docs (MAR-165, #315). The brittle hardcoded count assertion now derives its expected values from the scenario source.
- **Roadmap reconciled for v0.4.5** (G38/G39 marked shipped) (MAR-153, #291).

## [0.4.5] - 2026-07-23

### Added

- **Relocate code-evidence citations into per-doc `.evidence.md` sidecars (MAR-152, ADR 0064).** Every code-cited `docs/requirements`/`docs/architecture` doc's inline repo-source `path:line` citations now relocate into a companion `<doc-basename-without-.md>.evidence.md` sidecar (clause-anchor -> `[path:line, ...]`, human-auditable markdown) instead of living inline in the human body — the body keeps a stable clause anchor with no raw source citation. Wired into `create-requirements-executor`/`-verifier`, `create-architecture-executor`/`-verifier`, and `/acs:code`'s requirements-merge step + `code-verifier`'s Documentation dimension: each producer writes body + sidecar, and each verifier actively checks grounding (body-grep-to-0, sidecar-exists, anchor-join, amend-mode count-not-reduced) rather than passively trusting the sidecar. The doc-enumerating `test_mermaid_diagrams.py` walk now excludes `*.evidence.md` sidecars via a shared `tests/acs/evidence_sidecar.py` predicate. This repo's own docs are dogfood-migrated — 3 files / 18 in-scope citations (`docs/architecture/lld/runtime-coupling-inventory.md` 16, `docs/architecture/lld/flows/tabp-usage-read.md` 1, `docs/requirements/functional/tabp.md` 1) — a ground-truth correction of the design's "~26+~7" estimate. A new `tests/acs/test_evidence_sidecar_topology.py` coverage/topology gate proves G37's 100%-code-cited coverage was relocated, never reduced, and that C-22 DRAFT/human-confirm-required markers are unaffected. This is an **intentional, non-byte-identical migration** — it rewrites the 3 committed docs above, distinct from ADR 0065's byte-identical template-default guarantee. Counts stay 24/45/49; no new skill/agent/hook/schema/settings key.
- **Configurable create-design/create-spec section templates with byte-identical built-in defaults (MAR-151, ADR 0065).** Two new `formats.design_template` (default `design-default`) and `formats.spec_template` (default `spec-default`) settings keys, plus their `enforcement.design_sections` / `enforcement.spec_sections` section companions, let a consumer repo tailor the design/spec section shape and the structure gate — resolved identically to the shipped `formats.pr_description_template` (built-in name → `.acs/templates/<name>.md` → absolute path). Two built-in template files (`plugins/acs/templates/design-default.md`, `spec-default.md`) carry the default headings. The built-in defaults encode today's exact required-section lists verbatim, so with no key set create-design/create-spec output and the structure gate are byte-identical to before (a guard test locks `default == today's literal`). This child adds the settings + template + doc/ADR foundation; the skill/verifier wiring and the net-new create-spec blocking `structure` gate follow in the same PR.

### Changed

- **Delete `/acs:create-spec`; generalize its fold into `/code`'s plan phase for every lane; relocate the review-loop fixed point to `ticket.json` (MAR-156, ADR 0066, supersedes ADR 0006).** `/acs:create-spec` (skill, 3 agent files, both hook scripts, its `GATES`/`WORKFLOW_SKILLS` entries) no longer exists; `gate_code` is now an unconditional pass-through gated only on `create-ticket` completed, on every lane. `code/SKILL.md`'s fast-lane fold generalizes from TRIVIAL/SMALL-only to every lane: the code-planner self-authors the five-section spec content whenever `<partition>/specs/` is absent or empty, and still reads pre-existing specs unchanged otherwise (backward-compat for in-flight tickets). The mid-code "Stage re-introduction" escalation step that re-spawned the create-spec triad is removed entirely, no stub. code-verifier's "Spec conformance" dimension is replaced by "Acceptance-criteria conformance" — `ticket.json`'s `acceptance_criteria`/DoD re-read fresh every iteration, never the current plan artifact's restatement (the new review-loop fixed point); design-conformance folds into the existing Architecture/System-design dimensions; completeness and structure become dimension-1 sub-checks; consistency is retired (a folded artifact has no cross-file surface left to be inconsistent with); a new standalone blocking dimension 13 "Audience-style" judges the folded plan artifact's prose. `ship/SKILL.md`'s pipeline-order table and "Picking the next step" collapse to one lane-uniform walk order (`create-ticket → [create-design] → code → create-pr`), with zero remaining create-spec references. `pipeline-state.schema.json`'s `steps` enum and `settings.schema.json`'s `formats.spec_template`/`enforcement.spec_sections` keys are dropped; the append-only schema enums that still enumerate skill names elsewhere (`acs-messages.xsd`, `clarifications.schema.json`, `skill-state.schema.json`) and the statusline cosmetic maps are deliberately left untouched, for backward-compat with tickets minted before this change. The spec-time simplicity-evaluation gate (ADR 0037-0039) migrates into `code-planner.md`'s own decompose step rather than being retired.
- **Promoted the `audience-style` verifier dimension from advisory to BLOCKING and extended it to create-spec, with a clarify-ledger waiver path (MAR-150, ADR 0063).** The `audience-style` register check is now a blocking gate across the 8 producer verifiers that declare an `audience_style_profile` (create-design, create-prd, create-architecture, create-requirements, create-standards, create-quality, create-operations, create-principles) — reversing ADR 0057's advisory carve-out (`severity="info"`, "except the advisory"/"except the sanctioned") in each charter. `create-spec` gains the gate net-new: `create-spec/SKILL.md` declares an `audience_style_profile` (`engineers (implementation-contract prose)`) forwarded into its verify task, and `create-spec-verifier.md` adds a blocking `audience-style` dimension. A waiver safety valve reuses the existing clarification ledger — a register the coordinator records via `clarify.py --source assumption` is waived (emitted `severity="info"`) and does not block, so the pass bar is 0 **unwaived** audience-mismatch findings per run. The anchored per-skill profile mechanism (ADR 0057's hybrid) is retained — no deterministic style helper is added. create-project stays N/A; counts stay 24/45/49. The `tests/acs/test_structure_audience_verifiers.py` guard is rewritten from the advisory contract to the blocking contract.
- **Codified the "test filenames name the behavior, never a ticket id" convention and swept the existing suite to match (MAR-147).** The standing "never a ticket id in source" rule now explicitly extends to test module filenames: a test file is named by the component/behavior under test, never by a ticket id — the originating `MAR-<NNN>` reference lives in the module docstring instead. The rule is stated across the five pipeline guidance surfaces (the `code` and `create-spec` skills plus the `code-executor`, `code-planner`, and `create-spec-planner` agents) and in a new first-class `docs/standards/standards.md`, and is enforced by a new `tests/acs/test_test_naming_convention.py` guard. The 49 pre-existing `test_mar<NNN>_*.py` modules were renamed to component/behavior names as content-preserving `git` renames (class names, methods, assertions, and each module's own docstring ticket ref unchanged), with their inter-test docstring cross-references updated to the new names.

### Documentation

- Amended the PRD to add goals **G38** (readable, audience-aware, evidence-clean docs) and **G39** (configurable design/spec templates) ahead of building them (MAR-148, #279), and reconciled the roadmap's release-versions mapping after the v0.4.4 cut (MAR-146, #276).

## [0.4.4] - 2026-07-16

### Added

- **New `/acs:create-requirements` skill + functional/non-functional requirements model (G37 epic, MAR-142).** A new product-level producer skill bootstraps, elicits, or amends the living-requirements doc set, and `settings.requirements_path` now resolves a functional/non-functional split shared with `/acs:code`. Delivered as three children:
  - **Functional/non-functional settings-aware requirements model foundation (MAR-145, #272).** A new additive `requirements_layout` settings key (`functional_subdir`/`non_functional_subdir`, default `"functional"`/`"non-functional"`) lets `settings.requirements_path` resolve a functional and a non-functional subfolder. `/acs:code`'s requirements-merge step now classifies each merged requirement against a written functional-vs-NFR rubric (behavior vs. quality, default-to-functional tie-break) and routes it into the matching subfolder — the additive, per-area, no-overwrite merge semantics are unchanged, only the target subfolder is new. Documented in `docs/architecture/lld/contracts.md` and ADR 0060; requirements stays a living contract alongside the conformance chain, not a new verified level.
  - **Skill core + brownfield reverse-engineer mode (MAR-143, #273).** The skill reverse-engineers the `requirements/` doc set from an existing codebase — architecture-aware feature-area enumeration (`c4-container.md`/`c4-component.md`/`project-structure.md` when present, a codebase-inventory fallback otherwise), each extracted requirement DRAFT / human-confirm-required and code-cited, classified functional-vs-non-functional against the same rubric `/acs:code` uses and written into the settings-resolved `functional/`/`non-functional/` subfolders (augment-only-absent — never overwrites an existing area file). An interactive-confirm step presents the DRAFT baseline and any `[OPEN]` (ungroundable) points via the clarify ledger before the executor writes; the verifier gates on ≥90% coverage, 100% code-citation, and 0 silent omissions. See ADR 0061.
  - **Greenfield elicitation + uniform DRAFT discipline (MAR-144, #274).** The greenfield mode is now a real elicitation branch (mirroring `/acs:create-prd`'s greenfield mode) — when there is no meaningful codebase and the requirements set is absent, the skill elicits behavior/quality from the user, writes one `functional/<feature>.md` per behavioral feature and one `non-functional/<item>.md` per NFR item DRAFT-marked and cited to the user's answer (no code-citation expected), completing the brownfield/greenfield/amend three-mode set. The DRAFT / human-confirm-required, interactive-confirm discipline is now stated uniformly across all three modes (C-22), and the per-file functional/non-functional format is finalized (DRAFT marker + `MUST`/`SHOULD`/`MAY`/`[OPEN]`/`[ASSUMPTION]` prose, no new template). `docs/architecture/lld/contracts.md` now documents requirements as a living contract alongside the (unchanged) verified conformance chain, not a new chain level (Decision D1). See ADR 0062.

### Documentation

- Amended the PRD to add goal **G37** (brownfield requirements extraction / `/acs:create-requirements`) ahead of building it (MAR-140, #266), reconciled the roadmap's release-versions mapping after the v0.4.3 cut (MAR-139, #265), and deferred team-shared delivery state (G23) to post-GA behind a new M8 milestone (MAR-141, #267).

## [0.4.3] - 2026-07-14

### Added

- **Verifier-enforced generated-doc quality: readable, audience-aware structure + syntactically-valid Mermaid diagrams (G36 epic, MAR-136).** The doc-producing skills now enforce documentation quality on their own generated output — in any consumer repo, driven by each skill's own definition. Delivered as two children:
  - **Diagram-lint gate: 0 Mermaid syntax errors, verifier-enforced (child A, MAR-137, #262).** The heuristic Mermaid linter now ships inside the plugin at `plugins/acs/hooks/scripts/mermaid_lint.py` (promoted from `tests/acs/mermaid_lint.py`, same rule set and `lint_text`/`lint_file`/`Finding`/`main(argv)` API), so it travels to any consumer repo with acs installed. The `create-architecture` and `create-design` verifiers both invoke it via `${CLAUDE_PLUGIN_ROOT}/hooks/scripts/mermaid_lint.py` and treat any finding as a **blocking** failure — replacing the prior soft structural/grep check (architecture, dimension `mermaid-diagrams`) and "syntactically plausible" LLM judgment (design, dimension `completeness`) with a deterministic 0-syntax-error gate. The marketplace's own pre-commit hook and CI keep linting every committed doc via the repointed plugin path (ADR 0055).
  - **Structure/section-conformance floor (blocking) + audience-style gate (advisory), verifier-enforced (child B, MAR-138, #263).** Every one of the 7 prose-doc skills (`create-prd`, `create-architecture`, `create-design`, `create-principles`, `create-standards`, `create-quality`, `create-operations`) now declares its `required_sections` and an `audience_style_profile` in its own SKILL.md and passes both into its verify task. Each verifier gains two appended dimensions: a deterministic `structure` dimension invoking the new `plugins/acs/hooks/scripts/structure_lint.py` (stdlib-only; presence, non-empty, and declared-order checks) as a **blocking** gate, and an `audience-style` dimension that judges register/style against the declared profile as an **advisory** (`severity="info"`, never blocking) gate. `create-project` is explicitly N/A (its scaffold/manifest completeness check is its structure-conformance analog) — locked by a negative contract test (ADR 0056, ADR 0057).

### Documentation

- Amended the PRD to add goal **G36** (generated-doc readability + valid diagrams) ahead of building it (MAR-135, #258), and reconciled the roadmap's release-versions mapping after the v0.4.2 cut (MAR-134, #257).

## [0.4.2] - 2026-07-13

Delivers the **G17 epic** (first-class release versions + one-command release
cut) and the **consumer-general skills** program (every acs skill is
settings-driven and repo-agnostic — no skill hardcodes this marketplace's own
layout). This is the first release cut by the new `/acs:release` skill itself.

### Added

- **First-class release versions + one-command release cut (G17, epic MAR-128).**
  - **Settings-driven `/acs:release` cut skill (MAR-129, #251).** A new unhooked
    utility skill plus a stdlib-only `release_notes.py` helper that
    authoritatively drafts the `## [<version>]` CHANGELOG section from the
    merged-ticket archive since the last tag — cross-checked against
    `[Unreleased]` with a coverage report (N merged / M covered / K missing),
    never a silently empty section when >=1 ticket merged (defeats the v0.4.1
    empty-notes bug). The cut is **settings-driven / consumer-general**: a new
    `.acs/settings.json` `release` block declares which files hold the version
    (JSON pointers), the `source.ref`/extra-ref locations, the changelog path,
    tag format, base branch, and publish driver — this marketplace is
    configured as **profile #1**, and any JSON-manifest consumer repo can
    configure its own release. It bumps the version in both manifests +
    `source.ref` and opens an exempt `release/*` PR that **stops for a
    mandatory human merge**; the skill never tags or publishes itself, and the
    existing `release.yml` workflow (the profile's publish driver) is reused
    unchanged. Skill count 22->23; `UNHOOKED_SKILLS` 8->9 (`HOOKED_SKILLS` 14,
    `GATES` 14, agent files 42 unchanged). ADRs 0050-0054.
  - **First-class release versions in the create-prd roadmap (MAR-130, #255).**
    `/acs:create-prd` now authors and verifies a "Release versions" mapping
    table in `roadmap.md` (each release version -> the milestone(s)/epic(s) it
    delivers), with a verifier coverage sub-check that every committed
    milestone resolves to exactly one release version (0 orphan milestones).
    Additive and non-breaking (C-8); decoupled from the cut skill (ADR 0053).
- **Consumer-general skills (PRD amendment + engineering principle).**
  - **PRD constraint C-20 (MAR-132, #252).** Generalizes C-16 to all skills:
    every acs skill is consumer-repo-general and settings-driven, operating on
    the invoking repo via `.acs/settings.json` and never hardcoding this
    marketplace's own artifacts.
  - **Engineering-principles doc set (MAR-133, #254).** Stands up the repo's
    first `docs/principles/` doc set (activates `principles_path`) with the
    **Consumer-repo generality** principle — the verifier-enforceable form of
    C-20.

## [0.4.1] - 2026-07-12

### Added

- **Enforceable e2e integrity (G13) — epic MAR-124 (E2E-1 → E2E-3).** acs gains an
  opt-in, fail-closed e2e merge gate plus brownfield onboarding for it, and validates
  the G13 metric — everything guarded on `settings.e2e`/`suites.e2e` being configured
  (unset ⇒ zero new behavior). Delivered as three reviewed children:
  - **E2E-1 — required e2e merge gate (MAR-125).** New committed CI-workflow pair
    `plugins/acs/templates/ci/acs-e2e.yml` + `run-e2e.py` (stdlib runner resolving
    `suites["e2e"]` or the raw top-level `e2e` alias; fail-closed conclusion),
    mirroring the existing tests gate. `/acs:init` gains **Step 7f**, which auto-wires
    the `acs-e2e` required status check into branch protection via `gh api` when e2e
    is configured and the authenticated user is a repo admin, with a **report-once**
    manual-step safeguard otherwise. No new settings key. Makes `/acs:merge-pr`'s
    report-only CI read enforceable (documentation-only merge-pr change).
    ADRs 0045/0046/0047.
  - **E2E-2 — brownfield e2e scaffolding (MAR-126).** `/acs:standardize-project`
    additively scaffolds the `acs-e2e.yml` + `run-e2e.py` templates into an existing
    repo (`A`-status file adds only, opt-in, never overwrites an existing workflow,
    never wires branch protection), surfacing the wire-via-`/acs:init` step as a
    recommended follow-up. ADR 0048.
  - **E2E-3 — measured G13 metric (MAR-127).** Read-only validation of the G13 metric
    from existing artifacts (no new mechanism, no metrics panel) with an honest
    dogfood recording, plus product-doc reconciliation. ADR 0049.

## [0.4.0] - 2026-07-11

### Added

- **`/acs:create-principles` skill + `principles_path` settings key
  (MAR-117).** A new product-level, triad-keeping skill that bootstraps and
  maintains the consumer `principles/` doc set — `principles.md`
  (engineering principles + rationale) — reading the PRD and the
  `architecture_path` set as upstream (principles is itself upstream of
  `standards/`), delivered as a docs-only PR on its own delivery ticket
  (`create-principles-planner`/`-executor`/`-verifier`,
  `create-principles-state.json`). `principles_path` is added to
  `settings.schema.json` (optional `string | null`, default
  `docs/principles`, mirroring `quality_path`/`operations_path`) and
  defaulted by `/acs:init`'s Step-4 batch; one new coarse template ships
  under `plugins/acs/templates/principles/`.

- **`/acs:create-standards` skill + `standards_path` settings key
  (MAR-118).** A new product-level, triad-keeping skill that bootstraps and
  maintains the consumer `standards/` doc set — `coding-standards.md`,
  `conventions.md` (naming/layout/formatting), and `review-checklist.md` —
  reading the PRD, the `architecture_path` set, and the `principles_path`
  doc set (when set and present) as upstream, gracefully degrading when
  `principles_path` is unset or absent (`create-standards-planner`/
  `-executor`/`-verifier`, `create-standards-state.json`), delivered as a
  docs-only PR on its own delivery ticket. `standards_path` is added to
  `settings.schema.json` (optional `string | null`, default
  `docs/standards`, mirroring `principles_path`/`operations_path`) and
  defaulted by `/acs:init`'s Step-4 batch; three new coarse templates ship
  under `plugins/acs/templates/standards/`.

- **Conformance-chain extension: standards conformance checked by design +
  code verifiers (MAR-119).** `code-verifier`'s dimension 7 "Technical
  standards" is re-anchored to read the `standards/` doc set at
  `standards_path` as the source of truth (falls back to documented
  architecture when unset); `create-design-verifier`'s `consistency` and
  `nfr` dimensions gain a matching `standards` sub-check against the design
  decisions a `design.md` introduces (`dimension="standards"` findings).
  Both verdicts BLOCK only on changeset-introduced standards violations
  (`severity="blocking"`) and SURFACE pre-existing violations as flagged
  notes, never a silent waiver. `standards_path` is wired into both
  verifiers' `<constraints>` (present only when set), mirroring
  `architecture_path`/`adr_path`. The conformance chain extends to `PRD →
  architecture → principles → standards → design → specs → code` across
  `contracts.md`, `hld/overview.md`, `requirements/overview.md`,
  `requirements/workflow.md`, and `docs/README.md`. Traces **G10**
  (standards conformance & repo standardization).

- **`/acs:create-architecture` gains a `hld/project-structure.md` output
  (MAR-120).** The Output-contract table gains a standing row: the intended
  repo layout derived from the C4 container/component views, rendered as a
  Mermaid `flowchart` in directory-tree style — the canonical target
  `/acs:standardize-project` will audit an existing repo against. The
  addition ripples across `create-architecture-planner`/`-executor`/
  `-verifier` (Target doc set, doc-set list, and doc-set-completeness +
  C4-traceability checks) and is purely additive — every pre-existing
  Output-contract row and the Re-run mode's additive semantics are
  unchanged. Traces **G10**.

- **`/acs:standardize-project` skill — brownfield audit-and-scaffold
  (MAR-121).** A new triad-keeping workflow skill (not a `<set>_path`
  doc-set producer) that audits an EXISTING repo's `principles_path`,
  `standards_path`, `hld/project-structure.md`, and acs-readiness tooling,
  then additively scaffolds ONLY the missing docs/config/tooling as one
  reviewed PR — it never moves, renames, deletes, or rewrites existing
  source (`standardize-project-planner`/`-executor`/`-verifier`,
  `standardize-project-state.json`). The verifier re-runs
  `git diff --name-status` independently every iteration via a new
  `classify_additive_diff` helper and blocks on any `R`/`D` status or `M`
  outside the additive-surface allowlist (D6). Structural gaps outside the
  allowlist surface as `recommended_follow_ups` entries in the completion
  report and PR body — never auto-minted as tickets (D7). Each run creates
  its own delivery ticket (type `task`, "Brownfield project
  standardization"); no new settings key. Traces **G10**.

- **Epic complete — repo standardization & conformance (G10): MAR-117 →
  MAR-121.** `/acs:create-principles`, `/acs:create-standards`, and
  `/acs:standardize-project` together complete the standards-conformance
  epic (the `architecture → principles → standards → design → specs →
  code` conformance chain wired by MAR-119). Epic-final totals: 22 skills,
  42 agent files, 36 reachable agents, eleven triad-keeping skills.

### Fixed

- **Docs: refreshed stale reflection-topology counts across the acs docs
  (MAR-123).** INTERNALS, overview, roadmap, reflection, and prd now state
  the live-derived topology (22 skills, 42 agent files, 14 hooked skills, 11
  triad-keeping skills → 36 reachable agents, 6 orphaned apply-work
  planner/verifier files) after the producer-skill additions; a new
  `tests/acs/test_mar123_docs_topology.py` derives the counts live and pins
  the docs so the figures cannot silently drift again. Docs-only; no plugin
  behavior change.

- **`/acs:create-quality`, `/acs:create-operations`, `/acs:create-principles`,
  and `/acs:create-standards` no longer fail closed on every run (MAR-122).**
  The four doc-set producer skills were registered in `HOOKED_SKILLS` but had
  no entry in the `GATES` dict, so `run_pre`'s bare `GATES[skill]` subscript
  raised `KeyError`, caught by the fail-closed handler as exit 2 "unexpected
  error in gate" — blocking all four skills end-to-end in any hooked repo.
  Each now has its own registered gate requiring the architecture doc set
  (`hld/tech-stack.md`, mirroring `gate_create_project`), so a ready repo
  passes (exit 0) and a repo missing the architecture set gets the same
  actionable `GateError` message the other doc-set producers already give.

## [0.3.8] - 2026-07-07

### Added

- **`/acs:create-quality` skill + `quality_path` settings key (MAR-112).** A
  new product-level, triad-keeping skill that bootstraps and maintains the
  consumer `quality/` doc set — `test-strategy.md` and `coverage-policy.md`
  — reading the PRD's non-functional requirements and the `architecture_path`
  set as upstream, delivered as a docs-only PR on its own delivery ticket
  (`create-quality-planner`/`-executor`/`-verifier`, `create-quality-state.json`).
  `quality_path` is added to `settings.schema.json` (optional `string | null`,
  default `docs/quality`, mirroring `adr_path`) and defaulted by `/acs:init`'s
  Step-4 batch; two new templates ship under `plugins/acs/templates/quality/`.
- **`/acs:create-operations` skill + `operations_path` settings key (MAR-113).**
  A new product-level, triad-keeping skill that bootstraps and maintains the
  consumer `operations/` doc set — `release-process.md`, `runbooks.md`,
  `observability.md`, `incident-response.md`, and `test-scheduling.md` —
  reading the PRD's non-functional requirements and the `architecture_path`
  set as upstream, delivered as a docs-only PR on its own delivery ticket
  (`create-operations-planner`/`-executor`/`-verifier`,
  `create-operations-state.json`). `operations_path` is added to
  `settings.schema.json` (optional `string | null`, default
  `docs/operations`, mirroring `quality_path`) and defaulted by
  `/acs:init`'s Step-4 batch; five new templates ship under
  `plugins/acs/templates/operations/`.
- **`/acs:test` skill + `suites` settings key generalization (MAR-114).** A
  new unhooked, model-invocable utility skill that runs the product's
  configured test suites (all, or a `--suite`-selected subset), writes an
  auditable results artifact, and closes the loop on failures by minting,
  comment-bumping, or linking a regression ticket via direct `new-ticket.py`
  reuse. The `suites` settings key generalizes the existing `e2e` setting
  into a named-command map — `e2e` is retained as a soft-deprecated,
  load-time-normalized compatibility alias into `suites["e2e"]`, and
  `/acs:init` offers a one-time `e2e` to `suites.e2e` migration on re-run.
- **Shared ADR-0012 design-time doc-consistency step (MAR-115).** A single
  canonical analysis step, transcribed byte-identically into the planner
  phase of all six design-producing skills' planners
  (`create-prd`/`create-architecture`/`create-design`/`create-spec`/
  `create-quality`/`create-operations`): read the upstream and downstream
  doc-graph slice, detect gaps and staleness, and surface findings — the
  fixed shape `{kind: "gap"|"staleness", upstream, downstream, description,
  recommendation}` — through the existing clarification ledger; the user
  decides, the executor updates the affected docs as part of the same
  change, and the verifier confirms consistency. `create-quality-verifier`
  and `create-operations-verifier` each gain a matching sixth `consistency`
  check dimension. Internally, `plugins/acs/hooks/scripts/consistency_findings.py`
  is a new stdlib-only helper that validates a finding against this shape.
  ADR 0012 is flipped from `Proposed` to `Accepted`.

## [0.3.7] - 2026-07-06

### Added

- **`/acs:metrics` surfaces the G25 escalation metric on the delivery
  summary (MAR-109).** An additive `escalations` sub-object on the existing
  `delivery_summary` panel — no new panel key — reporting four tallies:
  total escalation events, count of fast-lane (TRIVIAL/SMALL-origin) tickets
  that escalated to ≥STANDARD (per-ticket, not per-event), de-escalation
  count, and silent-reversal count (down-direction events lacking a
  `confirmation_ref`; 0 on well-formed state). Computed from the
  `escalations` arrays already visited in the existing bounded single-pass
  workspace walk — no new state surface, no extra file read. Renders on both
  `/acs:metrics` surfaces (terminal and HTML); an absent/empty escalations
  array renders every tally as `0`, not "no data".

- **`/acs:code` gains a user-confirmed mid-flight de-escalation path, never
  automatic (MAR-108).** A new `acs_lib.py` writer, `confirm_deescalation`,
  is the only function capable of lowering a ticket's `size`/`stakes`/`lane`
  below its current confirmed value; it hard-requires a resolved, *answered*
  `clarify.py` ledger entry (an `"open"` or agent-authored `"assumed"` entry
  is refused, same as a missing one — `ValueError`, no write), recomputes
  `lane` via `derive_lane`, persists exactly like the upward path, and then
  records a `direction:"down"` audit event with a non-null `confirmation_ref`.
  It is reachable only from a boundary-only, explicitly user-confirmed
  subsection of the `/code` coordinator — never from the in-loop
  trigger-evaluation path or any subagent — so the upward-only negative
  guarantee holds for every automatic/unattended path.

- **`/acs:code`'s iteration-start escalation detection point and
  fold-boundary stage re-entry are now a formalized, contract-tested
  guarantee (MAR-107).** The shipped detection point (start of each
  iteration, after the prior verifier, before the current execute) is now
  named and tested so an escalation always lands before the next verifier
  pass; the monotone never-lowered ceiling raise, the no-restart guarantee,
  and the fast-lane-to-full-lane `create-spec` re-introduction are all
  contract-tested. Zero behavior change — no `acs_lib` function is modified.

- **`/acs:code`'s in-loop escalation now writes a durable audit-event trail
  and freezes its signal set (MAR-106).** A new `acs_lib.py` helper
  `record_escalation_event(tdir, skill, event)` appends a fixed 13-field event
  (from/to lane, from/to axes, trigger, source, ceiling before/after,
  direction, confirmation ref) to `runs[-1].escalations` on `code-state.json`,
  called from step (f) of the on-trigger escalation sequence after the
  axis/lane persistence — replacing the prior free-text coordinator note. The
  three shipped escalation triggers are normatively frozen, with the
  `high_stakes_paths` glob match as the sole deterministic, unit-tested
  signal; no new deterministic scope heuristic is introduced.

### Fixed

- **`/acs:init`'s CLAUDE.md managed-block writer (`upsert_managed_block`) now
  ends the file with exactly one trailing newline on every path, so a
  consumer `CLAUDE.md` no longer trips pre-commit's `end-of-file-fixer`
  (MAR-104).**

## [0.3.6] - 2026-07-05

### Added

- **`/acs:create-pr` requests CODEOWNERS-derived reviewers and syncs the
  remaining Project fields (MAR-103).** A new stdlib-only `codeowners.py`
  helper resolves PR reviewers from the repo's CODEOWNERS file
  (last-match-wins, team-slug-aware); the PR author is always dropped, and
  an empty or author-only result skips gracefully with an info finding
  instead of a hard failure. `/acs:create-pr` and `/acs:create-ticket` also
  sync Priority, Story Points, and Parent to the board's matching named
  Project field (fixed case-insensitive table, type-driven value mapping);
  a schema-undefined field is surfaced as an info finding, same as the
  existing Type/Status fallback.
- **`/acs:create-pr` moves the ticket's Project Status to In Review (MAR-102).**
  The tracker-metadata-fill Status-set call resolves the in-review option by
  case-insensitive name (`In Review`, then `Review`) on both the create and
  edit paths. When the board defines no such option, an info finding names
  it and how to add it; Status is left unchanged and the PR is unaffected.

## [0.3.5] - 2026-07-04

### Changed

- **`/acs:create-spec` gains a spec-time simplicity gate (MAR-88).** The
  planner evaluates each decomposition for a **materially** simpler
  alternative meeting the **same acceptance criteria**; the coordinator
  **surfaces** (never blocks) a finding for the user's **decision** —
  deconflicted from `code-verifier` dim. 12, planner-charter-only.

### Added

- **`/acs:create-pr` now sets PR assignee, ticket-type label, and GitHub
  Project membership (MAR-101).** For github-tracker-synced tickets, on both
  the create and edit paths, the PR carries assignee = PR author (via `gh`'s
  `@me`), the ticket-type label alongside `ACS` (idempotent creation), and is
  added to the configured GitHub Project with Status set; a schema-undefined
  Project field is surfaced as an info finding, not silently skipped.
  `local`/unsynced tickets are unaffected; a failed `gh` metadata call is
  surfaced as a finding and never aborts the PR.

## [0.3.4] - 2026-07-03

### Added

- **`/acs:init` offers version-pinned per-role models, per-role effort, and an
  explicit e2e choice (MAR-89).** A fresh `/acs:init` now actively offers, as
  first-class setup prompts: version-pinned model ids (`claude-opus-4-8` /
  `claude-sonnet-5`) for all four roles (planner/executor/verifier/coordinator)
  instead of only the coarse `opus`/`sonnet` tiers; per-role reasoning effort
  (`low|medium|high|xhigh|max|inherit`) as an explicit choice, including the
  coordinator-scope caveat; and the e2e suite as an explicit, candidate-detected
  offer rather than a silently-defaultable Step 4 key — so no user-settable
  configuration is reachable only by hand-editing `.acs/settings.json` (goal
  G21). Prose-only change to `init/SKILL.md` guarded by a new prose-contract
  test; no settings-schema, model-id/effort-validation, or broader guided-flow
  changes (those remain v0.4.0).

### Changed

- **`/acs:code` enforces Simplicity First + Surgical Changes restraint layer
  (MAR-2).** The code-executor's Charter gains two named authoring rules:
  **Simplicity First** (minimum code that solves the spec — no speculative
  features, no single-use abstractions, no unrequested configurability, no
  impossible-case error handling; if 200 lines can be 50, rewrite; apply the
  "would a senior engineer call this overcomplicated?" check) and **Surgical
  Changes** (every changed line traces to the spec; do not refactor or reformat
  adjacent code; only remove orphans your own change created; mention but never
  delete pre-existing dead code). The code-planner's file-map step now directs
  the minimal change surface and prohibits speculative scope. The
  code-verifier gains a new blocking **Simplicity & scope** dimension (dimension
  12) that flags overcomplication and out-of-scope edits as blocking findings
  looped back to the executor. Mirrored in the `/acs:code` SKILL doc and the
  shared requirements docs (skills.md, reflection.md). Generalizes the v0.3.1
  minimal-comment policy from comments-only to a full authoring-discipline
  contract.
- **`/acs:code`, `/acs:create-ticket`, `/acs:create-pr`, `/acs:merge-pr`
  reconcile the acs ticket id with the GitHub issue/PR (MAR-75).** Tracker
  sync now cross-references the acs ticket id and its GitHub records
  bidirectionally and GitHub-natively. `/acs:create-ticket` Step 5 stamps the
  acs ticket id on the synced issue body (`acs-ticket: {ticket_id}`, via the
  task/story/epic description templates) and fills the issue's GitHub fields —
  `ACS` + type labels, assignee when known, milestone when the repo uses one,
  and applicable Project fields (Status, Type) — surfacing, never silently
  skipping, a field the Project schema does not define. `/acs:create-pr` adds a
  native `Closes #<external.key>` bullet to the PR body's `## Ticket` section
  (so GitHub auto-links and auto-closes the issue on merge) and passes
  `--milestone` when one is used. `/acs:merge-pr`'s issue-close comment now
  carries the acs ticket id and a PR back-reference
  (`Merged {ticket_id} via PR #{pr.number} — {pr.url}`). `local`/unsynced
  tickets are unaffected; no enforced `pr_title`/`branch_name`/`commit_message`
  format string and no placeholder vocabulary changed.
- **`/acs:create-pr` renders the PR title from the tracker's native reference
  when the ticket is synced (MAR-80).** A new `{ticket_ref}` token for
  `formats.pr_title` renders `[#<issue-number>]` for a GitHub-synced ticket
  (`[<JIRA-KEY>]` for Jira) and falls back to the local acs ticket id
  (`[<ticket_id>]`) when unsynced — via a new `compute_ticket_ref` helper and a
  `--provider` flag threaded through the render-title call sites in the four
  tracker-aware skills; `branch_name` and `commit_message` stay id-based. The CI
  convention checker (`check-conventions.py`) and `acs_lib.validate_formats`
  both learn the `{ticket_ref}` token so the rendered title still passes the
  enforced conventions, and the default `pr_title` becomes
  `[{ticket_ref}] {title}`. Decisions recorded as ADRs.

### Fixed

- **`/acs:create-ticket` now syncs every fanned-out epic child to the tracker,
  not just the root ticket (MAR-84).** Epic children minted during Step 4 fan-out
  were never pushed to GitHub/Jira — Step 5's sync sequence only ever ran once,
  for the root, leaving every child's `external` `null`. Step 5 (both
  `create-ticket/SKILL.md` and `create-ticket-executor.md`) now defines a
  "tickets to sync" set (`root, unless imported` + `every child minted in Step
  4`, excluding product-flow delivery titles) and wraps the existing
  `gh`/`acli` sequence in a per-ticket loop, reusing the field-fill checklist
  verbatim for each ticket. A new stdlib-only helper,
  `plugins/acs/hooks/scripts/record-external.py`, is the deterministic write
  seam that stamps `external = {provider, key}` into one ticket's own
  `ticket.json` (and refuses, as defense in depth, to write onto a
  product-flow ticket). A per-ticket `gh`/`acli` failure is surfaced as a
  finding naming the ticket id and error and no longer aborts the rest of the
  batch — the loop continues, and the failed ticket's `external` stays `null`
  for a later retry. Product-flow delivery tickets ("Product definition
  (PRD)", "Product architecture doc set") remain unsynced by design.

## [0.3.3] - 2026-07-01

### Fixed

- **`/acs:init` now detects and auto-repairs a consumer `CLAUDE.md` that an
  earlier buggy run corrupted, and reports the repair.** v0.3.2 stopped the writer
  from *producing* a doubled block, but a repo already carrying a doubled or
  orphaned block (e.g. `2 BEGIN / 3 END` from the old `find`-based non-idempotency)
  still needed a human to hand-edit it. Step 7e now reads `CLAUDE.md` before
  writing, and when the new pure detector `acs_lib.managed_block_is_malformed`
  reports marker counts other than one `<!-- BEGIN acs-managed … -->` / one
  `<!-- END acs-managed -->`, the same `upsert_managed_block` collapses the entire
  span (first `BEGIN` → last `END`, `rfind`) to a single clean pair and
  `_strip_stray_markers` scrubs any orphan marker left in the surrounding text, so
  no doubled block or orphan `END` survives the next run. The step prints
  `repaired malformed acs-managed block in CLAUDE.md (was N BEGIN / M END -> 1/1)`
  and surfaces the repair in the completion report's Results/Findings, so a repair
  is never mistaken for a routine refresh. A first-time insert into a block-less
  `CLAUDE.md` is correctly reported as a normal write, not a repair. The heal
  preserves the user-owned content before and after the block byte-for-byte and is
  itself idempotent. Re-run `/acs:init` once to collapse any lingering corruption.

## [0.3.2] - 2026-07-01

### Fixed

- **`/acs:init` no longer writes a doubled, non-idempotent acs-managed block into
  the consumer `CLAUDE.md`.** Step 7e used to read the whole `CLAUDE.acs.md`
  template — which already ships a complete block (maintainer header + its own
  `BEGIN`/`END` markers) — and wrap it in a *second* marker pair, producing two
  `<!-- BEGIN acs-managed … -->` and two `<!-- END acs-managed -->` with the
  header sandwiched between them. Re-running degraded the file further because the
  writer located the closing marker with `find` (the inner `END`), orphaning the
  outer one. The writer now injects only the guidance **body** (new
  `acs_lib.managed_body_from_template`, which drops the header and the template's
  own markers) wrapped in exactly one pair, and `upsert_managed_block` locates the
  span with `rfind` and defensively strips any stray markers from the body. Result:
  a fresh write yields a single clean pair, re-runs are byte-identical, and a
  pre-existing doubled/legacy block self-heals to one clean pair — all while
  preserving the surrounding user-owned content byte-for-byte. Step 7e also gains a
  post-write self-check asserting a single marker pair. Re-run `/acs:init` to
  collapse an already-doubled block in an existing repo.

## [0.3.1] - 2026-06-29

### Changed

- **CLAUDE.md managed block now steers ticket work to `/acs:code` / `/acs:ship`
  and explains why hand-made PRs fail the gate.** The `/acs:init`-installed
  guidance (`CLAUDE.acs.md`) tells the assistant to implement/code a ticket via
  `/acs:code <ticket-id>` (or `/acs:ship`) and let `/acs:create-pr` open the PR,
  never a raw `gh pr create`. It makes the mechanism explicit: the pipeline
  renders the branch/title/body/label from **the project's own**
  `.acs/settings.json` formats, and the CI convention gate validates against the
  same file — so a pipeline-produced PR passes by construction while a hand-made
  one bypasses the rendering and fails. Re-run `/acs:init` to refresh the block
  in an existing repo.

- **`/acs:code` writes minimal, idea-only code comments (token discipline).**
  The code-executor now writes at most one short single-responsibility line per
  new function/class (SOLID — one unit, one job), never puts a ticket id in
  source comments or docstrings, and on edits only touches a comment the change
  actually invalidates (e.g. a changed parameter) — no re-comment passes over
  unchanged logic. Mirrored in the code-planner's documentation map and the
  `/acs:code` SKILL doc step. The `commit_message` format (which carries the
  ticket id) is unchanged.

- **Corrected stale agent-topology references to the post-MAR-60 shape.**
  `docs/requirements/overview.md` and `plugins/acs/docs/INTERNALS.md` no longer
  describe the old "27 subagents / 9 planner-executor-verifier triples" topology
  that predates apply-tier inlining (MAR-60); the counts now reflect the current
  triad-vs-inline split.

- **`/acs:code` doc-sync now reconciles factual prd.md/roadmap.md claims and
  flags intent divergence (MAR-65).** Execute step 4 is extended so the
  executor reconciles FACTUAL claims in `docs/product/prd.md` and
  `docs/product/roadmap.md` as part of the same changeset diff (agent/subagent
  counts, feature/epic shipped-vs-planned status, component topology, version
  numbers, file path references). Intent content (goals, NFR targets, scope,
  vision, requirements rationale) remains `/acs:create-prd`-owned: when a
  changeset contradicts stated intent, the executor flags the divergence in its
  execute-report `problems` field (surfaced in the coordinator result document
  and PR body) and NEVER rewrites intent content. The code-planner's
  documentation map now assesses prd/roadmap factual impact; the
  code-verifier's Documentation-consistency dimension (dimension 11) makes a
  stale factual claim a blocking finding and an intent contradiction an explicit
  flagged divergence (not a block). ADR-0007 is amended inline to record the
  extended scope, the factual-vs-intent boundary, the divergence rationale, and
  the enforcement note (status remains Accepted).

## [0.3.0] - 2026-06-28

### Added

- **Complexity-adaptive delivery — four-lane routing from size × stakes
  (MAR-56).** `/acs:create-ticket` now classifies each ticket on two
  user-confirmed axes (`size`, `stakes`) and derives a deterministic `lane`
  (`TRIVIAL` / `SMALL` / `STANDARD` / `COMPLEX`) via `derive_lane()`, persisted
  to `ticket.json`, `pipeline-state.json`, and `tickets-index.json`. The lane
  drives how much process the pipeline applies; the default is full/standard
  rigor and lighter lanes are opt-in (rigor is never silently dropped).

- **Verifier-as-gate with lane-driven verify depth (MAR-58).** acs is
  autonomous-first: the verifier subagent is the in-loop quality gate on
  *every* lane (it always runs). `verify_depth(size, stakes)` scales only the
  iteration ceiling — `light` (single pass, `VERIFY_ITERATION_CAP["light"]=1`)
  for TRIVIAL/SMALL low/normal-stakes tickets, `full` (up to 3 iterations + the
  11-dimension review + e2e when configured) for STANDARD/COMPLEX and all
  high-stakes tickets — with a high-stakes floor to `full`. The TDD/coverage
  gate runs in full in every lane and is never trimmed by depth selection.

- **Trivial/small fast-lane: spec authoring folded into `/code` (MAR-59).** On
  the TRIVIAL/SMALL lanes, `gate_code` no longer requires a standalone
  `/acs:create-spec` run or a populated `specs/` directory; spec authoring
  (with acceptance criteria mapped to tests) is folded into `/acs:code`'s plan
  phase by the code-planner, and `/acs:ship` skips the standalone create-spec
  step for those lanes. STANDARD/COMPLEX/absent/unknown lanes stay fail-closed
  on the full create-spec path. The TDD/coverage hard-fail and verifier-as-gate
  (light cap 1, no inline human gate) are preserved on the fast lane.

- **Apply-tier inlining: create-pr / merge-pr / create-ticket run inline
  (MAR-60).** The three apply-work skills run deterministic-inline (coordinator
  + at most one executor), never a planner/executor/verifier triad, in every
  lane — generalizing the proven merge-pr exempt-PR inline shape. Every
  load-bearing apply step, post-hook, and canonical `states` key is preserved;
  the six triad-keeping skills (create-spec, code, create-prd, create-design,
  create-architecture, create-project) are unchanged. ~$0.10 inline vs ~$0.70
  triad per apply step (G14/G15).

- **Mid-flight lane escalation, upward-only (MAR-57).** A ticket whose true
  size/stakes turn out higher than its classification is automatically
  escalated to a higher-rigor lane mid-run (on the first higher-stakes signal:
  a verifier finding, a touched `high_stakes_paths` glob, or an explicit
  request) — recomputing lane + verify depth via `escalate_lane()` and
  re-persisting, without restarting, and re-introducing any skipped stage.
  De-escalation is guaranteed never automatic or silent: no unattended path
  lowers a ticket's lane or authoritative size/stakes below a user-confirmed
  value (an interactive downgrade command is deferred to a later ticket).

- **`/acs:init` prompts for per-role models on a fresh init.** Model selection
  is now a first-class setup step: a Recommended preset
  (planner/verifier/coordinator = opus, executor = sonnet), Inherit-session-
  model, or Custom per role. Re-runs only ask whether to change current values.

- **Behavioral-eval coverage for all 16 skills.** The `skill_triggers` routing
  eval now covers every skill: the 14 model-invocable ones by description, and
  the 2 user-only ones (`install-hooks`, `update`) by an explicit-invocation
  probe plus a negative-routing probe that asserts `disable-model-invocation`
  is honored. A new free, deterministic `update_migration` scenario certifies
  `/acs:update`'s local logic offline — numeric semver comparison
  (installed vs latest) and the Step-6 migration checks (settings validate
  against the schema; workspace requirement enforced).

### Changed

- **PRD/roadmap reconciled to the shipped verifier-as-gate model.** The
  complexity-adaptive PRD/roadmap previously described a three-tier model that
  dropped the verifier on trivial tickets behind a human-approval gate; the
  docs now describe the autonomous-first model that actually shipped (verifier
  gates on every lane; lane-driven verify depth; no inline human-approval gate;
  PR review is the human checkpoint).

- **In-process stdlib XML validation is now the default fast path (MAR-61).**
  `validate_xml.py` now validates every message via the in-process
  `validate_structurally()` engine (pure stdlib, zero subprocess) instead of
  spawning `xmllint` per message.  `xmllint` is retained as an opt-in
  authoritative check via `ACS_XML_AUTHORITATIVE=1` (PATH-guarded; absent
  xmllint never blocks a verdict).  The in-process engine matches xmllint for
  the following covered violation classes: bad root element, missing/invalid
  attribute, bad ticket-id pattern, out-of-order children, wrong list-item tag,
  bad status/severity enum, duplicate maxOccurs=1 sequence children
  (cardinality), xs:decimal grammar for cost-usd (no exponent, no inf/nan, no
  underscores), and the closed content model — undeclared attributes (the XSD
  has no anyAttribute/wildcard) and element children inside text-only
  (xs:string) leaves are both rejected, matching xmllint.  A parity corpus
  (`TestValidators` in `tests/acs/test_acs_plugin.py`) asserts identical
  pass/fail verdicts for each of these classes across both paths.

- **`validate_batch()` / `batch_overall_ok()` — new Python-callable batch
  validation API (MAR-61 AC-4).** `validate_batch(messages)` accepts a list
  of XML message strings and returns a per-message `(ok, errors)` tuple list
  in a single call with zero subprocess spawns; `batch_overall_ok(results)`
  returns `False` when any member is invalid.  The batch API calls the
  in-process `validate_structurally()` engine and is importable directly from
  `validate_xml.py`; `main()` and the CLI are unchanged (AC-6 back-compat).

- **Clarify-batching coordinator contract (MAR-61 AC-7).** All 9 hooked
  coordinator skill bodies and `docs/requirements/skills.md` now document the
  grouped-ask rule: when ≥2 clarifications are open, the coordinator presents
  all of them in ONE grouped interaction instead of serial round-trips.  Each
  answer is recorded as its own `clarify.py add` entry (one `C-<n>` per
  question, `--source` preserved); no question may be skipped, merged, or
  auto-answered outside the existing `--source assumption --rationale "..."`
  rule.  A `TestClarifyBatchingContract` suite in `test_skill_contracts.py`
  asserts grouped-ask presence, per-question ledger-entry documentation, and
  zero-auto-answer documentation across all 9 skills.

- **`/acs:merge-pr` is now agent/model-invocable (MAR-42).** Removed
  `disable-model-invocation` from the skill; the readiness gate (CI, approvals,
  conflicts, protections) and the repo's branch protection are the merge brakes,
  by whoever invokes. Because invocation source (agent vs user) is not reliably
  detectable, an **approving review is now required for every merge** (mitigation
  m6, the require-APPROVED-for-all fallback; see
  [ADR 0028](../../docs/adr/0028-merge-pr-agent-invocable.md)) — including on
  repos that require no review. `/acs:ship` still stops at create-pr. Authorised
  by the PRD Vision amendment in MAR-45.

### Fixed

- **`acs-conventions` workflow no longer cancels its own required check (MAR-43).**
  The concurrency block previously used `cancel-in-progress: true`. When a PR is
  created with `gh pr create --label ACS`, the `pull_request` trigger fires for
  both `opened` and `labeled` near-simultaneously, producing two runs in the same
  concurrency group. The cancelled run left a non-SUCCESS conclusion on the
  required "Branch / PR / commit conventions" check, which branch protection
  treated as unmet and blocked the PR (observed as PR #96). Setting
  `cancel-in-progress: false` in both `plugins/acs/templates/ci/acs-conventions.yml`
  and `.github/workflows/acs-conventions.yml` lets all concurrent runs complete;
  GitHub records the latest run's conclusion. The per-PR concurrency group is
  retained for cross-PR isolation.

### Added

- **Two-skill metrics split: `/acs:metrics` (PM view) + `/acs:usage` (usage view) (MAR-14).**
  The former single-view `/acs:metrics` skill is split into two narrowly-scoped
  utility skills over one shared stdlib aggregator:

  - **`/acs:usage`** is a new model-invocable utility skill (skill count 15 → 16,
    unhooked) that renders the **usage view**: usage summary (total cost, total
    working time, total runs, plus four averages — avg working time per ticket and
    per merged PR, avg cost per ticket and per merged PR), cost + time per ticket
    by pipeline step with the four averages (Panel 3), and token burn by role
    (Panel 6). Backed by `metrics_aggregate.py` (shared superset) then
    `metrics_render.py --view usage`. Read-only; no network call; no config key.

  - **`/acs:metrics`** is re-scoped to the **PM view**: delivery summary (headline
    KPIs — tickets done/total, PRs merged, avg lead/cycle, coverage pass rate),
    throughput by status/type (Panel 1), pipeline funnel + distinct PRs (Panel 2),
    ISSUES (id/title/status/type/GitHub key), PROGRESS (per-epic done/total +
    burn-up visual), DEADLINE ("not set" degraded frame — deadline tracking requires
    a `due_date` ticket field, wired in Child 3 / MAR-15), coverage achieved vs
    target (Panel 4), review iterations before the verifier passed (Panel 5), and
    lead + cycle time per ticket (Panel 7). Invokes `metrics_render.py --view pm`.

  **Shared mechanism.** `metrics_aggregate.py` emits one superset JSON carrying all
  panel keys for both views (the PM union usage full set; no panel appears in both
  views). `metrics_render.py` gains four new view entrypoints —
  `render_pm_terminal`, `render_pm_html`, `render_usage_terminal`,
  `render_usage_html` — selected by the new `--view {pm,usage}` CLI flag (bare
  `metrics_render.py` with no `--view` defaults to the PM view; both skills invoke
  the renderer with the flag explicitly). The existing `render_terminal` /
  `render_html` entrypoints and `--view all` remain for back-compat.

  **DEADLINE panel** ships as a "not set" B1-compliant degraded frame in this
  release (the panel key is always present; it renders "not set" without error).
  Child 3 / MAR-15 wires real due-date data via a `due_date` field on the ticket.

- **Ticket `due_date` field + live DEADLINE panel (MAR-15).** The DEADLINE panel
  in `/acs:metrics` (PM view) now derives and displays real on-track/overdue
  status from each ticket's `due_date`:

  - **`due_date` on `ticket.json`** is a new optional ISO-8601 date field
    (`YYYY-MM-DD` or null; additive, back-compatible — existing tickets with no
    `due_date` are valid and the panel degrades gracefully to "not set").
    `/acs:create-ticket` elicits and sets `due_date`; the `--due-date` option on
    `new-ticket.py` accepts and validates the value (malformed input is rejected
    with a non-zero exit).
  - **DEADLINE panel — live derivation.** `metrics_aggregate.py` reads each
    ticket's `due_date` (from the `ticket.json` already opened per ticket) and
    derives: *overdue* when `due_date < now` and the ticket is not done;
    *on-track* otherwise.  The panel shows one row per ticket with a `due_date`,
    plus a roll-up summary.  A workspace with no parseable `due_date` on any
    ticket degrades to the "not set" state (B1 — the panel key is always
    present; no crash).  An empty workspace keeps `deadline == "no data"`.
  - **Read-only.** Aggregator and renderer write nothing; the only new write is
    `due_date` at create-ticket.  No network call; no new config key.
    Deterministic: the reference "now" is the same instant stamped into
    `meta.generated_at` (pinnable in tests); the renderer reads no clock.

  This supersedes the MAR-14 interim "not set" degraded frame.

- **Distinct-PR counting via `created_pr_numbers` + idempotent backfill (MAR-13 spec 01).**
  `prs.created` in `metrics.json` now counts **distinct PRs** rather than completed
  `create-pr` run invocations — a single PR re-triggered multiple times no longer
  inflates the metric.  `update_metrics` gains an optional `pr_number` parameter;
  when `pr_created` is truthy and `pr_number` is a positive integer not already
  recorded, it is appended to a sorted de-duped `prs.created_pr_numbers` list and
  `prs.created` is set to `len(created_pr_numbers)` (idempotent: re-runs with the
  same number are a no-op).  A one-time idempotent `backfill_distinct_pr_count`
  helper heals already-inflated history by recomputing `created_pr_numbers` from
  the distinct positive `states.pr.number` values across all active and `archive/`
  partitions; re-running it is safe and produces the same result.  The
  `created_pr_numbers` field is additive on the `prs` object (no schema break); all
  other metric paths (`tokens`, `cost_usd`, `prs.merged`, ticket counts) are
  unchanged.  No new runtime dependency; no network call.
- **Lead/cycle re-cycle hardening + per-ticket re-work count (MAR-13 spec 02).**
  Panel 7 (`metrics_aggregate.py`) now carries an explicit overlap-safe guarantee:
  `aggregate()` never raises when a ticket's `code.started_at` falls after its
  `merge-pr.ended_at` (a re-cycled or overlapping step span) — the affected
  `cycle_seconds` value renders as `"no data"` and a `meta.degraded` entry (panel 7)
  is appended; one row per ticket is always returned; nothing is written.  This
  guarantee is documented in the `_elapsed_seconds` and `_panel7_row` docstrings and
  is now covered by a dedicated cycle-inversion test
  (`test_cycle_inversion_yields_no_data`).  In addition, each Panel-7 per-ticket row
  gains a new additive `rework_count` integer field (>= 0) equal to the count of
  distinct positive PR numbers recoverable from that ticket's `create-pr-state.json`
  in the resolved partition; 0 when the file is absent, malformed, or carries no
  positive PR number.  `rework_count` is read-only (zero writes), stdlib-only, and
  is not averaged at the panel level — it is per-ticket metadata next to
  `lead_seconds` / `cycle_seconds`.  No schema break; no new config key; no network
  call.
- **Pipeline-default `CLAUDE.md` guidance + exempt non-ticket merge path (MAR-9).**
  Two changes that make the acs pipeline the *automatic* path in an installed
  repo and close the non-ticket dead end. (1) `/acs:init` gains an opt-in
  (default-on) step that writes an idempotent, marker-delimited **acs-managed
  block** into the repo's `CLAUDE.md` (from the new `templates/CLAUDE.acs.md`),
  steering every Claude session to ship via `/acs:ship` instead of a raw
  `gh pr create` — re-runs replace only the block, never the surrounding
  content. (2) `/acs:merge-pr --pr <n>` (also `#n` or a PR URL) lands a
  legitimate one-off **exempt** PR: it runs the same four readiness checks and
  branch/worktree cleanup as the ticket path but resolves no ticket, writes no
  partition/state, and skips tracker sync and archiving (bumping only the repo
  `pr_merged` metric). `skill-start.py --pr` validates the PR carries the
  configured `exempt_label` (or an `exempt_branches` head) and refuses +
  redirects to `/acs:merge-pr <ticket-id>` when the PR looks ticket-backed. The
  existing ticket-backed merge flow and every other gate are unchanged.
- **`/acs:metrics` — read-only delivery dashboard (MAR-5).** A new
  model-invocable utility skill that renders dashboard panels for the current repo —
  throughput by status/type, pipeline funnel, cost and time per ticket by step,
  coverage achieved vs target, review iterations before the verifier passed, and
  token burn by role (planner/executor/verifier). Backed by the stdlib-only
  `metrics_aggregate.py` helper, which aggregates the panels from existing
  workspace artifacts and emits one JSON object (every panel key always present;
  degradation is an in-band "no data" marker, never a missing key). The skill is
  read-only: it writes no file, makes no network call, and adds no config key.
- **Deterministic cross-surface metrics renderer (MAR-5).** Rendering is now a
  deterministic stdlib helper `metrics_render.py` that consumes the aggregate
  JSON and emits the dashboard panels on two surfaces: a Unicode block-bar
  **terminal** dashboard for the Claude Code CLI (default) and a self-contained
  **HTML** component (`--html`, inline CSS, no external fetch) handed to
  `show_widget` verbatim on Claude Desktop / claude.ai. The skill now **routes**
  (aggregate → render) instead of model-composing the layout, and the
  deterministic terminal renderer **supersedes** the former model-improvised
  Markdown-table fallback. `metrics_render.py` is stdlib-only, never imports
  `show_widget`, is read-only, and is deterministic (identical JSON in →
  byte-identical output; no clock read in render) — unit-tested to the same 90%
  coverage bar as the aggregator.
- **`/acs:metrics` delivery-flow metrics (MAR-7).** The dashboard now surfaces
  delivery-flow timing on both render surfaces: **Panel 3** gains four **averages**
  summary rows — avg working time and avg cost, each per ticket and per merged PR
  (a zero denominator renders "no data") — and a **new Panel 7 — Lead + cycle time
  per ticket** shows per-ticket **lead** (`ticket.json.created_at` → `merge-pr`
  end) and **cycle** (`code` start → `merge-pr` end) wall-clock times plus their
  averages, with humanized `d`/`h`/`m`/`s` durations. Aggregated additively in
  `metrics_aggregate.py` and rendered in `metrics_render.py` (terminal + HTML),
  read-only and deterministic, with every "no data" value rendering a present "no
  data" cell — no schema, config, or network change.

## [0.2.0] - 2026-06-14

### Added

- **`/acs:init` toolchain preflight (Step 0b).** Init now checks every external
  tool the full workflow needs up front and offers to install the missing ones
  (consent-gated, platform-aware) instead of failing mid-pipeline on a missing
  `gh` or `pre-commit`. Backed by `acs_lib.check_toolchain()` — the single
  source of truth listing `git`, `python3`, `gh`, `pre-commit`, `xmllint`,
  `acli` with kind (required | recommended | optional, bumped by tracker
  provider) and per-platform install commands — plus `acs_lib.missing_tools()`.
  The Step 8 summary now also confirms the full skill set is ready.

- **CI enforcement of acs conventions (opt-in via `/acs:init`).** A new Step 7c
  offers to scaffold repo-side enforcement so a PR that never went through
  `/acs:create-pr` is still held to the same conventions before it can merge.
  It installs:
  - `.github/workflows/acs-conventions.yml` — a `pull_request` check (re-runs on
    title/body edits and label changes) that validates **branch name**, **PR
    title**, **PR description sections**, the **`ACS` label**, and (opt-in)
    **commit-message** format.
  - `.acs/ci/check-conventions.py` — a self-contained, stdlib-only checker that
    compiles the committed `formats.*` strings into regexes (the same vocabulary
    the pipeline renders from) and reads `ticket_prefix` + `formats` from the
    committed `.acs/settings.json`; **no acs install is needed on the runner**.
    It is FAIL-CLOSED (no committed conventions → error + "run /acs:init") and
    runs in `--mode pr` (CI), `--mode pre-push`, or `--mode commit-msg` (local
    hooks) — the same checker and the same configured formats everywhere.
  - Optional **local git hooks** that enforce conventions *before* push, against
    the SAME configured `formats.*`/`enforcement.*`: `commit-msg` validates the
    commit subject against `formats.commit_message` as it is written, and
    `pre-push` validates `formats.branch_name` + the push range's commit
    subjects. Installed via the pre-commit framework (tracked, shared across the
    team) or as raw `.git/hooks/*` (per-clone). PR title/description stay CI-only
    (they don't exist until a PR is open).
  - New **`enforcement`** settings block (`schemas/settings.schema.json`):
    `checks.*` toggles, `exempt_branches` globs, `exempt_label`, `require_label`,
    and `pr_description_sections`.
- **New skill `/acs:install-hooks`** — the `pre-commit install` equivalent for
  acs: installs this clone's local `commit-msg` + `pre-push` hooks (per-clone,
  user-invoked). It ensures the `.acs/ci/` files exist (copying them from the
  plugin if needed), then installs via the pre-commit framework when the repo
  uses it or via raw git hooks otherwise. A committed `.acs/ci/install-hooks.sh`
  lets a teammate who only cloned the repo run it (`sh .acs/ci/install-hooks.sh`)
  without the acs plugin. `/acs:init` Step 7c now copies the hook scripts +
  installer into `.acs/ci/` and points at this command.
- **No-bypass gate guidance.** Because branch/title are cosmetic and the proof
  of pipeline use lives in the workspace outside the repo, the check is *mandatory
  to merge* but the real gate is a **required status check on a protected default
  branch**. Step 7c detects repo-admin (`gh api .permissions.admin`) and either
  configures branch protection via `gh api` or prints the one-time admin command,
  with a configurable **`acs-exempt` label + branch allowlist** escape hatch for
  releases and bot PRs.

## [0.1.6] - 2026-06-14

### Fixed

- `/acs:init` now reliably gitignores `<repo>/.acs/settings.local.json`. The
  Step 5 ignore step is rewritten to run on **every** init (fresh and re-run,
  even when no keys changed), so a repo first initialized by an older acs that
  has the file but no ignore rule gets retro-fixed. It uses `git check-ignore`
  instead of an exact-line `grep` (a broader existing rule like `.acs/` now
  counts as ignored, so no duplicate line is appended) and guarantees a
  trailing newline before appending so the entry can't glue onto the last line
  of an existing `.gitignore`.

## [0.1.5] - 2026-06-14

### Changed

- Unified release versioning: the marketplace catalog and the `acs` plugin now
  share **one version** and a single `v<version>` release tag. The separate
  `marketplace-v<version>` tag scheme and its workflow are retired. Cutting a
  release now bumps `version` in both `.claude-plugin/marketplace.json` and
  `plugins/acs/.claude-plugin/plugin.json` to the same value and points the acs
  `git-subdir` `source.ref` at the new `v<version>` tag; CI enforces that the
  two versions match. Existing `marketplace-v*` tags remain valid in history.

## [0.1.3] - 2026-06-13

### Changed

- **Breaking**: marketplace `name` renamed from `gms-plugins` to `gms-marketplace`.
  Existing consumers must migrate:
  1. Rename the key in `extraKnownMarketplaces` (managed settings or
     `~/.claude/settings.json`) from `"gms-plugins"` to `"gms-marketplace"`.
  2. Re-run `claude plugin install acs@gms-marketplace` (the old
     `acs@gms-plugins` reference no longer resolves).

## [0.1.2] - 2026-06-13

### Fixed

- Plugin failed to install on current Claude Code (manifest validation:
  `Unrecognized key: "displayName"`), leaving `acs@gms-marketplace` uninstallable
  even after the v0.1.1 hooks fix. Removed the unsupported `displayName` key
  from `plugin.json`; the marketplace lists the plugin by `name` +
  `description`. Caught by the M2-0 validation spike
  ([docs/product/m2-0-validation-spike.md](../../docs/product/spikes/m2-0-validation-spike.md)).

## [0.1.1] - 2026-06-13

### Fixed

- Plugin failed to load on install with "Duplicate hooks file detected"
  because `plugin.json` declared `"hooks": "./hooks/hooks.json"` — a file
  Claude Code already auto-loads by convention. Removed the redundant
  manifest key so the plugin loads cleanly on a fresh install (GMS-5).

## [0.1.0] - 2026-06-12

Initial release.

### Added

- Claude Code plugin marketplace manifest (`.claude-plugin/marketplace.json`)
  listing the `acs` plugin; install with
  `claude plugin marketplace add <github-url>`.
- 12 skills: `/acs:init`, `/acs:ship`, `/acs:handoff`, `/acs:create-prd`,
  `/acs:create-architecture`, `/acs:create-project`, `/acs:create-ticket`,
  `/acs:create-design`, `/acs:create-spec`, `/acs:code`, `/acs:create-pr`,
  `/acs:merge-pr`.
- 27 subagents: planner/executor/verifier triples for each of the 9 workflow
  and product-level skills, driving the plan -> execute -> verify reflection
  cycle (max 3 iterations).
- Hook-gated pipeline: a `PreToolUse` dispatcher plus pre/post hooks per
  hooked skill — each skill refuses to run (exit 2) until its predecessor's
  run completed, post-hooks finalize run state and release locks, and a
  `SessionEnd` safety net marks interrupted runs.
- Workspace state outside the consumer repo: per-ticket partitions
  (`ticket.json`, `pipeline-state.json`, `design.md`, `specs/`, phase
  artifacts, result documents) plus repo-level `tickets-index.json`,
  `counters.json`, `metrics.json`, per-checkout session pointers, and
  `archive/` for merged tickets.
- Helper CLIs: `skill-start.py`, `new-ticket.py`, `handoff.py`,
  `validate_xml.py` (under `hooks/scripts/`).
- JSON Schemas for every workspace document
  (`plugins/acs/schemas/*.schema.json`).
- XSD-defined XML messaging (`plugins/acs/schemas/acs-messages.xsd`):
  `task`, `result`, and `handoff` messages between coordinator and subagents.
- Description templates (`plugins/acs/templates/`): `epic-default.md`,
  `story-default.md`, `task-default.md`, `pr-default.md`.
- Unit test suite (`tests/`) and CI: tests on Python 3.9 and 3.12, JSON and
  JSON Schema validation, XSD validation, hook-script byte-compilation, and
  skill/agent frontmatter checks.
- Automated release workflow: tags `v<version>` and publishes a GitHub
  release from the matching changelog section when the plugin manifest
  version changes on `main`.

[Unreleased]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.3.4...HEAD
[0.3.4]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.3.3...v0.3.4
[0.3.1]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.1.6...v0.2.0
[0.1.6]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.1.5...v0.1.6
[0.1.5]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.1.3...v0.1.5
[0.1.3]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/globalmindsolution/gms-marketplace/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/globalmindsolution/gms-marketplace/releases/tag/v0.1.0
