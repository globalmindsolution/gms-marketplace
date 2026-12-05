"""Contract tests for the prose layer: SKILL.md and agent definitions.

Skills and agents are product code written in markdown — a stale path, a
missing section, or a contradiction with the deterministic layer breaks the
pipeline even when every Python test passes. This module pins the structural
invariants that INTERNALS.md / AUTHORING.md declare, so drift fails CI
instead of surfacing mid-pipeline. (Behavioral quality — does the model
follow the prose — is the agentic-e2e tier, not unit-testable.)
"""

import glob
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLUGIN = os.path.join(REPO_ROOT, "plugins", "acs")
sys.path.insert(0, os.path.join(PLUGIN, "hooks", "scripts"))
import acs_lib as lib  # noqa: E402

sys.path.insert(0, os.path.join(REPO_ROOT, "tests", "acs"))
from acs_case import tracker_body  # noqa: E402
from skill_text import acs_writes, skill_contract  # noqa: E402

#: One recorded `gh` transcript, shared by the MAR-101/102/103 acceptance
#: criteria below. MAR-525 moved their mechanism out of prose and into
#: acs_lib.forge, so the criteria are read from a replay instead of a regex --
#: the fixture is what "tests use recorded tracker JSON fixtures" means.
_PROJECT_FIELDS = {"fields": [
    {"id": "f-status", "name": "Status", "dataType": "SINGLE_SELECT",
     "options": [{"id": "opt-todo", "name": "Todo"},
                 {"id": "opt-in-review", "name": "In Review"}]},
    {"id": "f-type", "name": "Type", "dataType": "SINGLE_SELECT",
     "options": [{"id": "opt-task", "name": "Task"}]},
    {"id": "f-priority", "name": "Priority", "dataType": "SINGLE_SELECT",
     "options": [{"id": "opt-high", "name": "High"}]},
    {"id": "f-points", "name": "Story Points", "dataType": "NUMBER"},
    {"id": "f-parent", "name": "Parent", "dataType": "TEXT"},
]}
_PROJECT_ITEMS = {"items": [{"id": "item-1", "projectId": "PVT_1",
                             "content": {"url": "https://example.invalid/pull/42"}},
                            {"id": "item-2", "projectId": "PVT_1",
                             "content": {"url": "https://example.invalid/issues/9"}}]}
_SYNC_TICKET = {"id": "SHOP-1", "type": "task", "assignee": "dana",
                "milestone": "v1", "priority": "high"}


def _sync_calls():
    """The gh calls `acs.py tracker sync` makes for one fully-populated ticket.

    MAR-525 moved create-ticket Step 5's enumeration out of prose, so the ACs
    that pinned it read the calls instead of a regex over the skill.

    The body file is REAL. The recorded runner never opens `--body-file`, so a
    made-up path used to work here -- which meant this fixture could not have
    noticed that nothing writes one. Every field it sets is a property
    `ticket.schema.json` declares (see
    `TestCreateTicketSyncFixtureIsAValidTicket`), so the calls below are the
    calls a real ticket produces, not ones a fixture-invented key conjures."""
    responses = dict(_PROJECT_RESPONSES)
    responses.update(_ISSUE_RESPONSES)
    gh = lib.Gh(responses=responses)
    workdir = tempfile.mkdtemp(prefix="acs-sync-calls-")
    try:
        body = os.path.join(workdir, "tracker-body.md")
        with open(body, "w", encoding="utf-8") as fh:
            fh.write("## Description\n\nBulk import.\n")
        lib.tracker_sync_one(gh, {"tracker": {"github": {"owner": "acme",
                                                         "project_number": 7}}},
                             dict(_SYNC_TICKET), body)
    finally:
        shutil.rmtree(workdir, True)
    return gh.calls


#: The REST calls (ADR-0149) as Gh fixture prefixes.
_R = "gh api repos/{owner}/{repo}"
_ISSUE_CREATE = _R + "/issues -X POST"
_ISSUE_RESPONSES = {
    _ISSUE_CREATE: (0, "https://example.invalid/issues/9\n", ""),
    _R + "/issues/9": (0, "", ""),
    _R + "/milestones": (0, json.dumps({"title": "v1", "number": 1}) + "\n", ""),
}

_PROJECT_RESPONSES = {
    _R + "/issues/42": (0, "", ""),
    _R + "/pulls/42/requested_reviewers": (0, "", ""),
    "gh api user": (0, "me-login\n", ""),
    _R + "/labels -X POST": (0, "", ""),
    _R + "/pulls/42/files": (0, "src/a.py\ndocs/b.md\n", ""),
    "gh project item-add": (0, "", ""),
    "gh project item-list": (0, json.dumps(_PROJECT_ITEMS), ""),
    "gh project field-list": (0, json.dumps(_PROJECT_FIELDS), ""),
    "gh project item-edit": (0, "", ""),
}

# The 22 hooked skills. The skills-independence refactor added the five
# Build/Test coordinators (analyze-requirements, create-impl-plan,
# create-api-contract, create-test-docs, create-e2e-tests); ADR-0126 added the
# two low-level Design skills (create-data-design, create-flows) beside
# create-design; ADR-0134 moved create-api-contract among them; ADR-0135
# renamed create-design to create-tech-design; ADR-0145 added manage-roadmap;
# ADR-0152 added brainstorm.
HOOKED_SKILLS = ["brainstorm", "create-prd", "manage-roadmap", "create-architecture", "create-ticket",
                 "breakdown-ticket", "create-tech-design", "create-api-contract", "create-data-design",
                 "create-flows", "analyze-requirements", "create-impl-plan",
                 "create-test-docs", "code",
                 "review-code", "run-e2e-tests",
                 "docs-sync", "create-e2e-tests", "create-pr",
                 "merge-pr", "audit-design", "audit-security"]
# The unhooked skills, mirroring acs_lib.UNHOOKED_SKILLS (a second,
# separately maintained copy by design -- this module never imports the
# registry for it).
# `code`'s four delivery-path legs (ADR-0095). They are hooked -- each is a real
# Skill call and passes `code`'s own gate -- but they are NOT in HOOKED_SKILLS:
# that list drives the per-skill lifecycle-script assertions, and a leg runs
# `skill-start.py --skill code`, not one of its own. They own no agents either;
# they spawn `code`'s. What they DO owe is every contract a skill owes, which
# read_skill_contract resolves by following their pointers into
# skills/code/references/.
CODE_PATH_LEGS = ["code-trivial", "code-small", "code-standard", "code-complex"]
ALL_SKILLS = (HOOKED_SKILLS + CODE_PATH_LEGS
              + ["setup", "ship", "handoff", "update", "release", "set-doc-status"])
#: Every role acs spawns, and its kind (survey / write / judge).
ROLES = list(lib.AGENT_ROLES)
ROLE_KINDS = dict(lib.ROLE_KINDS)

#: The subagents each skill owns -- the approved per-skill topology, written
#: out here rather than derived, so a skill cannot quietly grow (or lose) a
#: role. Subagents are named for what the skill's own logic needs; no skill
#: gets a generic planner/executor/verifier triad, and a mechanical skill
#: (create-ticket, create-pr, merge-pr) owns none and runs inline.
EXPECTED_AGENTS = {
    "analyze-requirements": ["analyst", "impact-analyst", "impact-reviewer"],
    # ADR-0138: one draft author per ticket type, and a judge over the draft.
    # breakdown-ticket owns none -- it runs inline, like the fan-out it absorbed.
    "create-ticket": ["bug-author", "epic-author", "reviewer", "story-author",
                      "task-author"],
    # ADR-0152: ideators diverge one per lens, an author writes the brief.
    "brainstorm": ["ideator", "author", "reviewer"],
    "create-prd": ["surveyor", "author", "reviewer"],
    # ADR-0145: the roadmap, out of create-prd into a skill of its own.
    "manage-roadmap": ["surveyor", "author", "reviewer"],
    "create-architecture": ["architect", "gap-analyst", "reviewer"],
    # ADR-0135: renamed from create-design, its judge from design-reviewer.
    "create-tech-design": ["designer", "reviewer"],
    "create-data-design": ["designer", "gap-analyst", "reviewer"],
    "create-flows": ["designer", "gap-analyst", "reviewer"],
    "create-impl-plan": ["planner", "plan-reviewer"],
    # ADR-0134: a Design skill, so it surveys the code against the living
    # api docs like data-design and flows do.
    "create-api-contract": ["contract-author", "contract-reviewer", "gap-analyst"],
    "create-test-docs": ["test-designer", "trace-reviewer"],
    "code": ["implementer"],
    "review-code": ["lens", "adjudicator"],
    "create-e2e-tests": ["test-writer", "suite-runner"],
    # ADR-0137: a gap analyst per feature over the living LLD it keeps current.
    "docs-sync": ["doc-updater", "drift-reviewer", "gap-analyst"],
    "audit-design": ["gap-analyst"],
    "audit-security": ["adjudicator", "auditor"],
}

# Which agent roles each skill owns -- READ FROM THE TREE (ADR-0092), and
# asserted equal to EXPECTED_AGENTS below.
AGENT_ROLES = lib.skill_agents()


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def frontmatter(text, path):
    parts = text.split("---\n", 2)
    assert len(parts) >= 3 and parts[0] == "", "%s: missing frontmatter" % path
    return parts[1], parts[2]


class TestSkillContracts(unittest.TestCase):
    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def test_all_skills_exist_no_strays(self):
        found = sorted(os.path.basename(os.path.dirname(p))
                       for p in glob.glob(os.path.join(PLUGIN, "skills", "*", "SKILL.md")))
        self.assertEqual(found, sorted(ALL_SKILLS))

    def test_frontmatter_and_name_matches_directory(self):
        for name in ALL_SKILLS:
            text = read(self.skill_path(name))
            fm, _body = frontmatter(text, name)
            self.assertRegex(fm, r"(?m)^name: %s$" % re.escape(name))
            self.assertRegex(fm, r"(?m)^description: \S")

    def test_hooked_skills_call_their_lifecycle_scripts(self):
        """`acs step start` / `acs step finish` replaced skill-start.py and the
        per-skill post hooks in the prose (§4.8), and `--step` replaced
        `--skill`: the name validates against the resolved workflow now, not
        against an argparse enum. `validate_xml.py` is gone with the XSD."""
        for name in HOOKED_SKILLS:
            body = read_skill_contract(name)
            self.assertIn("acs.py\" step start", body, name)
            self.assertRegex(body, r"--step %s\b" % re.escape(name), name)
            # the post-hook, not `acs step finish`: `run_post` is a SUPERSET -- it calls finish_step AND derives states, writes the index, and releases the lock. `acs step finish` does only the run half, so a skill that ends there leaves verifier_passed underived (which shuts the create-pr brake for ever), the index unwritten and the lock held.
            if name == "code":
                # `/acs:code` is a DISPATCHER: it invokes a delivery-path leg
                # and the leg runs the lifecycle, under `code`'s own hooks and
                # in `code`'s own step directory. Its contract says so rather
                # than carrying a finish it never performs.
                self.assertIn("post-code.py", body, name)
            else:
                self.assertIn('post-%s.py" --result-file' % name, body, name)
            self.assertNotIn("validate_xml.py", body, name)

    def test_every_skill_has_completion_report(self):
        for name in ALL_SKILLS:
            self.assertIn("## Completion report (normative)",
                          read_skill_contract(name), name)

    def test_hooked_skills_have_clarification_ledger_rule(self):
        for name in HOOKED_SKILLS:
            body = read_skill_contract(name)
            self.assertIn("Clarification ledger first.", body, name)
            self.assertIn("clarify.py", body, name)

    def test_coordinator_tool_restrictions(self):
        for name in HOOKED_SKILLS + ["ship"]:
            fm, _ = frontmatter(read(self.skill_path(name)), name)
            self.assertRegex(fm, r"(?m)^disallowed-tools: Edit, NotebookEdit$", name)
        for name in ("setup", "handoff", "update"):
            fm, _ = frontmatter(read(self.skill_path(name)), name)
            self.assertNotIn("disallowed-tools", fm, name)
        # /acs:set-doc-status moves a status ONLY through `acs.py design
        # status` (ADR-0130): it may not hand-edit a front-matter block.
        fm, _ = frontmatter(read(self.skill_path("set-doc-status")), "set-doc-status")
        self.assertRegex(fm, r"(?m)^disallowed-tools: Edit, NotebookEdit, Write$")

    def test_ship_no_per_step_subagent_spawn(self):
        # /acs:ship drives the pipeline by invoking each step skill DIRECTLY via
        # the Skill tool — not by spawning a general-purpose subagent per step
        # (a subagent cannot spawn the step skill's planner/executor/verifier).
        # Guard the antipattern, not exact positive wording, so the test stays
        # stable across legitimate future edits to the direct-invocation prose.
        body = read(self.skill_path("ship"))
        self.assertNotIn('subagent_type: "general-purpose"', body)
        self.assertNotIn("one subagent per step", body)
        self.assertIsNone(re.search(r"spawn a fresh subagent", body, re.IGNORECASE))

    def test_every_skill_is_model_invocable(self):
        # No skill sets disable-model-invocation. The flag is enforced by the
        # CLI, which refuses the Skill call outright ("cannot be used with
        # Skill tool due to disable-model-invocation") while leaving the slash
        # command working -- the exact opposite of what it was used for here.
        # Six of the eight skills that carried it are dispatched BY another
        # skill's Skill-tool call (see the next test), so the flag broke both
        # folds: /acs:create-docs (since removed, ADR-0124) could not start one of its four doc legs and
        # /acs:project could not start either of its two. The registry said so
        # all along -- skill_legs()'s own docstring is "stays Skill-invocable,
        # but whose only user-facing command is the entry point it serves" --
        # and the frontmatter contradicted it.
        #
        # "Not user-facing" is carried by the DESCRIPTION, which is what
        # steers routing: each leg opens "Internal leg of /acs:<entry>, not a
        # user-facing command", and the entry point says to run it instead.
        for name in ALL_SKILLS:
            fm, _ = frontmatter(read(self.skill_path(name)), name)
            self.assertNotIn("disable-model-invocation", fm, name)

    def test_every_skill_a_skill_dispatches_is_invocable(self):
        """The check that would have caught it: a `Skill(acs:x)` call in one
        skill must name a skill the model is allowed to invoke."""
        called = {}
        for name in ALL_SKILLS:
            for target in re.findall(r"Skill\(acs:([a-z0-9-]+)\)",
                                     read(self.skill_path(name))):
                if target != name:
                    called.setdefault(target, set()).add(name)
        self.assertTrue(called, "no skill dispatches another; the fold is gone")
        for target, callers in sorted(called.items()):
            self.assertIn(target, ALL_SKILLS,
                          "%s dispatches unknown skill %s"
                          % (sorted(callers), target))
            fm, _ = frontmatter(read(self.skill_path(target)), target)
            self.assertNotIn(
                "disable-model-invocation", fm,
                "%s is dispatched via Skill() by %s, so the CLI must be "
                "allowed to dispatch it" % (target, ", ".join(sorted(callers))))

    def test_the_internal_legs_are_the_ones_their_entry_points_dispatch(self):
        """The registry and the skills must agree on who dispatches whom."""
        legs = lib.skill_legs()
        self.assertTrue(legs, "the registry must declare the internal legs")
        for leg, entry in sorted(legs.items()):
            self.assertIn("Skill(acs:%s)" % leg, read(self.skill_path(entry)),
                          "%s is registered as %s's leg but %s never "
                          "dispatches it" % (leg, entry, entry))

    def test_merge_pr_is_agent_invocable(self):
        # MAR-42: /acs:merge-pr is agent/model-invocable; the readiness gate +
        # branch protection are the merge brakes, and merges require an APPROVED
        # review (m6). The old user-action-only invariant must be gone.
        text = read(self.skill_path("merge-pr"))
        fm, body = frontmatter(text, "merge-pr")
        self.assertNotIn("disable-model-invocation", fm,
                         "merge-pr must not set disable-model-invocation (MAR-42)")
        self.assertNotIn("User action only", body,
                         "merge-pr must drop the 'User action only' section (MAR-42)")
        self.assertNotIn("user-invoked only", body,
                         "merge-pr must drop the 'user-invoked only' framing (MAR-42)")
        self.assertIn("Invocation and safety model", body,
                      "merge-pr must carry the new invocation/safety section (MAR-42)")
        self.assertRegex(body, r"(?i)reviewDecision`? is `?APPROVED",
                         "merge-pr approvals dimension must require APPROVED (m6)")

    def test_no_forked_context_in_frontmatter(self):
        # context: fork would break clarifying questions (AUTHORING.md)
        for name in ALL_SKILLS:
            fm, _ = frontmatter(read(self.skill_path(name)), name)
            self.assertNotRegex(fm, r"(?m)^context:", name)
            self.assertNotRegex(fm, r"(?m)^model:", name)


class TestAgentContracts(unittest.TestCase):
    def agent_path(self, skill, role):
        return os.path.join(PLUGIN, "agents", "%s-%s.md" % (skill, role))

    def test_the_tree_matches_the_approved_topology(self):
        self.assertEqual(
            dict((k, sorted(v)) for k, v in AGENT_ROLES.items()),
            dict((k, sorted(v)) for k, v in EXPECTED_AGENTS.items()))

    def test_all_agents_exist_no_strays(self):
        expected = sorted("%s-%s.md" % (s, r)
                          for s, roles in EXPECTED_AGENTS.items() for r in roles)
        found = sorted(os.path.basename(p)
                       for p in glob.glob(os.path.join(PLUGIN, "agents", "*.md")))
        self.assertEqual(found, expected)

    def test_frontmatter_name_description(self):
        for skill, roles in AGENT_ROLES.items():
            for role in roles:
                fm, _ = frontmatter(read(self.agent_path(skill, role)), skill + role)
                self.assertRegex(fm, r"(?m)^name: %s-%s$" % (re.escape(skill), re.escape(role)))
                self.assertIn("not for direct invocation", fm)
                self.assertNotRegex(fm, r"(?m)^model:")    # settings.json owns models
                self.assertNotRegex(fm, r"(?m)^effort:")

    def test_role_tool_restrictions(self):
        """Every role that surveys or JUDGES is read-only on the repo: no Write
        tool at all, since its own workspace files go through `acs.py write`
        (ADR-0136); only a `write` role mutates the repo. A reviewer that can
        edit what it is reviewing is not a reviewer."""
        for skill, roles in AGENT_ROLES.items():
            for role in roles:
                name = "%s-%s" % (skill, role)
                fm, _ = frontmatter(read(self.agent_path(skill, role)), name)
                if ROLE_KINDS[role] in ("survey", "judge"):
                    self.assertRegex(fm, r"(?m)^tools: Read, Glob, Grep, Bash$", name)
                else:
                    self.assertRegex(fm, r"(?m)^disallowedTools: Agent, Skill$", name)
                    self.assertNotRegex(fm, r"(?m)^tools:", name)  # writers keep broad access

    def test_grounding_section_everywhere(self):
        for skill, roles in AGENT_ROLES.items():
            for role in roles:
                body = read(self.agent_path(skill, role))
                self.assertIn("## Grounding (anti-hallucination)", body,
                              "%s-%s" % (skill, role))
                if ROLE_KINDS[role] == "judge":
                    self.assertIn("police grounding", body, "%s-%s" % (skill, role))

    def test_phase_is_the_role(self):
        """The `phase=` a subagent echoes is its role, so the SubagentStop
        snapshot lands at `iter-<n>/<role>-message.xml`."""
        for skill, roles in AGENT_ROLES.items():
            if skill == "review-code":
                continue  # untracked fan-out: the coordinator persists what they return
            for role in roles:
                body = read(self.agent_path(skill, role))
                self.assertRegex(body, r'<result skill="%s" phase="%s"'
                                 % (re.escape(skill), re.escape(role)),
                                 "%s-%s" % (skill, role))

    def test_phase_artifact_mandated(self):
        """Every agent writes its own per-iteration report, named for its role."""
        special = {"lens": "lens-", "adjudicator": "adjudication"}
        for skill, roles in AGENT_ROLES.items():
            for role in roles:
                body = read(self.agent_path(skill, role))
                if skill == "create-impl-plan" and role == "planner":
                    # The deliverable IS the plan: the planner writes the
                    # single per-run draft plan.md the coordinator publishes,
                    # beside its iter-<n>/planner.json report.
                    self.assertIn("steps/create-impl-plan/plan.md", body,
                                  "create-impl-plan-planner missing plan.md draft")
                kind = special.get(role, role)
                self.assertRegex(body, r"iter-<n(?:>|\b)[^\n]*%s" % re.escape(kind),
                                 "%s-%s missing iter-<n>/%s artifact" % (skill, role, kind))

    def test_no_stale_heredoc_claims(self):
        # the drift this session actually found — keep it dead: no agent
        # invents a shell-redirect write of its own (`cat > f <<EOF`); the one
        # heredoc an agent uses is `acs.py write`'s (ADR-0136)
        for path in glob.glob(os.path.join(PLUGIN, "agents", "*.md")):
            body = read(path)
            self.assertNotIn("no Write tool", body, path)
            self.assertNotIn("heredoc", body, path)
            self.assertNotRegex(body, r"cat\s*>[^\n]*<<", path)

    def test_every_agent_writes_state_through_acs_write(self):
        """ADR-0136: the workspace lives in the MAIN checkout's
        .acs/state-machine, where a worktree session's Write/Edit is refused. Every agent writes its own
        partition files through `acs.py write` (a quoted heredoc), and none
        is told to use the Write tool for them."""
        cmd = re.compile(r'`python3 "\$\{CLAUDE_PLUGIN_ROOT\}/hooks/scripts/acs\.py" write '
                         r"(?:--append )?\S+ <<'ACS_EOF'`")
        for path in glob.glob(os.path.join(PLUGIN, "agents", "*.md")):
            body = read(path)
            name = os.path.basename(path)
            self.assertRegex(body, cmd, name)
            self.assertIn("`ACS_EOF` alone on the last line", body, name)
            self.assertIn("never the Write or Edit tool", body, name)
            self.assertNotIn("with the Write tool", body, name)
            self.assertNotIn("Write it with the Write", body, name)

    def test_result_is_final_message(self):
        for skill, roles in AGENT_ROLES.items():
            for role in roles:
                body = read(self.agent_path(skill, role))
                self.assertIn("<result", body, "%s-%s" % (skill, role))
                self.assertIn("FINAL message", body, "%s-%s" % (skill, role))

    def test_no_generic_triad_names_survive(self):
        """No agent prose or skill spawns an `acs:<skill>-executor`,
        `-verifier` or `-planner` any more."""
        for pattern in ("skills/*/SKILL.md", "skills/*/references/*.md", "agents/*.md"):
            for path in glob.glob(os.path.join(PLUGIN, pattern)):
                self.assertIsNone(
                    re.search(r"acs:[a-z-]+-(?:executor|verifier)\b", read(path)),
                    "%s still names a generic executor/verifier agent" % path)


class TestCrossReferences(unittest.TestCase):
    """Every path the prose tells the model to use must exist on disk."""

    def collect_bodies(self):
        for pattern in ("skills/*/SKILL.md", "agents/*.md"):
            for path in glob.glob(os.path.join(PLUGIN, pattern)):
                yield path, read(path)

    def test_referenced_helper_scripts_exist(self):
        for path, body in self.collect_bodies():
            for script in set(re.findall(r"hooks/scripts/([a-zA-Z0-9_\-]+\.py)", body)):
                target = os.path.join(PLUGIN, "hooks", "scripts", script)
                self.assertTrue(os.path.isfile(target),
                                "%s references missing script %s" % (path, script))

    def test_referenced_schemas_exist(self):
        for path, body in self.collect_bodies():
            for schema in set(re.findall(r"schemas/([a-zA-Z0-9_\-\.]+\.(?:xsd|json))", body)):
                target = os.path.join(PLUGIN, "schemas", schema)
                self.assertTrue(os.path.isfile(target),
                                "%s references missing schema %s" % (path, schema))

    def test_skills_reference_existing_agents(self):
        for path, body in self.collect_bodies():
            for skill, role in set(re.findall(
                    r"acs:(%s)-(%s)\b"
                    % ("|".join(sorted(lib.registered_skills(), key=len, reverse=True)),
                       "|".join(sorted(ROLES, key=len, reverse=True))), body)):
                target = os.path.join(PLUGIN, "agents", "%s-%s.md" % (skill, role))
                self.assertTrue(os.path.isfile(target),
                                "%s references missing agent %s-%s" % (path, skill, role))

    def test_referenced_templates_exist(self):
        for path, body in self.collect_bodies():
            for name in set(re.findall(r"\b(pr|epic|story|task)-default\b", body)):
                target = os.path.join(PLUGIN, "templates", "%s-default.md" % name)
                self.assertTrue(os.path.isfile(target), "%s -> %s-default" % (path, name))


class TestExemptPrDocs(unittest.TestCase):
    """MAR-9 (spec 04): the exempt --pr merge path must stay surfaced in the
    merge-pr skill prose and the docs. The /acs:setup CLAUDE.md managed block
    MAR-9 also pinned is gone: setup configures conventions and CI only and
    writes nothing into a consumer's CLAUDE.md, so those two assertions are
    inverted into guards that it stays gone."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def doc_path(self, *parts):
        return os.path.join(PLUGIN, *parts)

    def test_merge_pr_argument_hint_includes_pr_form(self):
        fm, _ = frontmatter(read(self.skill_path("merge-pr")), "merge-pr")
        self.assertRegex(
            fm, r'(?m)^argument-hint: "\[ticket-id\] \| --pr PRNUMBER"$')

    def test_merge_pr_has_exempt_mode_section(self):
        # Read the contract, not one file: the exempt mode moved into
        # `references/exempt-pr-mode.md` so a routine ticket merge never loads
        # it. What must not vanish is the mode, not its address.
        body = read_skill_contract("merge-pr")
        self.assertIn("Exempt non-ticket PR mode", body)

    def test_setup_writes_no_claude_md_managed_block(self):
        body = read(self.skill_path("setup"))
        self.assertNotIn("CLAUDE.acs.md", body)
        self.assertNotIn("upsert_managed_block", body)
        self.assertFalse(os.path.exists(os.path.join(PLUGIN, "templates", "CLAUDE.acs.md")))

    def test_internals_mentions_exempt_pr_merge(self):
        body = read(self.doc_path("docs", "INTERNALS.md"))
        self.assertIn("--pr", body)
        self.assertNotIn("CLAUDE.acs.md", body)
        self.assertIn("acs writes nothing into a consumer's `CLAUDE.md`",
                      " ".join(body.split()))

    def test_readme_mentions_exempt_pr_merge(self):
        body = read(self.doc_path("README.md"))
        self.assertIn("--pr", body)
        self.assertIn("CLAUDE.md", body)

    def test_changelog_mentions_exempt_pr_merge(self):
        body = read(self.doc_path("CHANGELOG.md"))
        self.assertIn("(MAR-9)", body)
        self.assertIn("--pr", body)


class TestMergePrBehindAutoUpdate(unittest.TestCase):
    """MAR-47 (spec 03): pin the BEHIND→update-branch prose contract across
    the behavior surfaces (SKILL.md, and `references/merge.md` — the charter
    the coordinator follows inline, once the merge-pr executor agent) and the
    exempt --pr path. Additive existence/co-occurrence assertions only — they enforce AC-6
    (and AC-1, AC-2, AC-4 across surfaces) so a future edit that drops or
    reverts the carve-out fails CI. No existing assertion is modified."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def test_skill_behind_routes_to_update_branch(self):
        body = read(self.skill_path("merge-pr"))
        # Basic existence: update-branch is present in the skill prose.
        self.assertIn("update-branch", body,
                      "SKILL.md must mention update-branch (MAR-47 AC-1)")
        # Co-occurrence: BEHIND and update-branch must appear in proximity,
        # proving the routing (not unconditionally report-only).
        self.assertIsNotNone(
            re.search(r"BEHIND.*update-branch|update-branch.*BEHIND", body, re.DOTALL),
            "SKILL.md must co-locate BEHIND and update-branch (MAR-47 AC-1)")
        # C-7 verdict tokens, re-homed from the deleted planner to the file
        # that actually records the carve-out's outcome.
        self.assertIn("was BEHIND", body,
                      "SKILL.md must carry the 'was BEHIND' verdict token (MAR-47 C-7)")
        self.assertIn("auto-updated", body,
                      "SKILL.md must carry the 'auto-updated' verdict token (MAR-47 C-7)")

    # MAR-47 AC-2's planner-side assertion is gone with the planner (ADR-0092):
    # /acs:merge-pr's own prose forbids spawning one, so that file never ran
    # and pinning the BEHIND carve-out in it pinned nothing. The requirement is
    # asserted where it executes — the SKILL.md test above (AC-1) and the
    # merge-reference test below, which also carries the BEHIND-only guard.
    def merge_reference_path(self):
        # /acs:merge-pr spawns no subagent: its executor charter became the
        # reference the coordinator follows inline.
        return os.path.join(PLUGIN, "skills", "merge-pr", "references", "merge.md")

    def test_merge_reference_behind_routes_to_update_branch(self):
        body = read(self.merge_reference_path())
        # Basic existence: update-branch is present in the merge reference.
        self.assertIn("update-branch", body,
                      "merge-pr/references/merge.md must mention update-branch (MAR-47 AC-2)")
        # BEHIND-only guard: the reference must scope the update-branch step
        # strictly to when mergeStateStatus == BEHIND (AC-2 — SKIP otherwise).
        self.assertIsNotNone(
            re.search(
                r"(?i)(only when.*BEHIND|BEHIND.*only|skip.*if.*BEHIND"
                r"|mergeStateStatus != BEHIND)",
                body),
            "merge-pr/references/merge.md must carry the BEHIND-only guard for update-branch "
            "(MAR-47 AC-2 — 'SKIP if mergeStateStatus != BEHIND')")

    def test_conflict_and_timeout_fallbacks_in_skill(self):
        body = read(self.skill_path("merge-pr"))
        # Verbatim load-bearing fallback tokens (design.md lines 238-239).
        # A future edit that drops either fallback will be caught here.
        self.assertIn("update-branch conflict", body,
                      "SKILL.md must carry 'update-branch conflict' fallback stop_reason "
                      "(MAR-47 AC-4)")
        self.assertIn("branch updated but required CI still running", body,
                      "SKILL.md must carry CI-timeout fallback stop_reason (MAR-47 AC-4)")

    def test_conflict_and_timeout_fallbacks_in_merge_reference(self):
        body = read(self.merge_reference_path())
        # Same two verbatim fallback tokens must appear in the merge reference
        # independently — asserting both surfaces catches a partial edit that
        # updates only the skill or only the reference.
        self.assertIn("update-branch conflict", body,
                      "merge-pr/references/merge.md must carry 'update-branch conflict' "
                      "fallback stop_reason (MAR-47 AC-4)")
        self.assertIn("branch updated but required CI still running", body,
                      "merge-pr/references/merge.md must carry CI-timeout fallback "
                      "stop_reason (MAR-47 AC-4)")

    def test_exempt_pr_path_behind_routes_to_update_branch(self):
        # C-10 extension: the BEHIND carve-out applies to the exempt --pr path
        # as well as the ticket path (clarifications.json:104-113).
        body = read_skill_contract("merge-pr")
        # Exempt section heading must be present (also asserted by TestExemptPrDocs).
        # The section lives in `references/exempt-pr-mode.md`; the contract read
        # keeps the proximity windows below measuring the same contiguous prose.
        self.assertIn("Exempt non-ticket PR mode", body,
                      "the merge-pr contract must carry the 'Exempt non-ticket "
                      "PR mode' section")
        # update-branch must appear within 3000 chars after the exempt heading,
        # proving the exempt section itself was amended — not just the ticket path.
        self.assertIsNotNone(
            re.search(r"(?s)Exempt non-ticket PR mode.{0,3000}update-branch", body),
            "the exempt section must mention update-branch within 3000 chars "
            "of its heading (MAR-47 C-10)")
        # BEHIND must also appear within that window.
        self.assertIsNotNone(
            re.search(r"(?s)Exempt non-ticket PR mode.{0,3000}BEHIND", body),
            "the exempt section must mention BEHIND within 3000 chars "
            "of its heading (MAR-47 C-10)")


class TestApplyTierInline(unittest.TestCase):
    """MAR-60 (spec 05): pin the apply-tier inline contract across create-pr,
    merge-pr, and create-ticket. Assertions enforce MAR-55 invariant (b) —
    'Apply-work (create-pr, merge-pr, create-ticket) is always
    deterministic-inline, never a triad' — tightened since to the coordinator
    alone: these skills spawn no subagent at all and follow their own
    `references/` charter inline — and the AC-1 through AC-7 acceptance
    criteria from the ticket.
    These tests are written first (TDD RED) and turn green after specs 01-04
    apply the SKILL.md and doc rewrites. No existing assertion is modified."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def doc_path(self, *parts):
        return os.path.join(REPO_ROOT, *parts)

    # ------------------------------------------------------------------ Group 1
    # AC-1, AC-2: no planner / no verifier spawn in each apply-work SKILL.md.

    def test_create_pr_no_planner_verifier_spawn(self):
        """AC-1/AC-2 [create-pr]: SKILL.md must not spawn -planner or -verifier."""
        body = read(self.skill_path("create-pr"))
        self.assertIsNone(
            re.search(r"acs:create-pr-planner", body),
            "AC-1 [create-pr]: SKILL.md must not spawn acs:create-pr-planner subagent")
        self.assertIsNone(
            re.search(r"acs:create-pr-verifier", body),
            "AC-1 [create-pr]: SKILL.md must not spawn acs:create-pr-verifier subagent")
        self.assertIsNone(
            re.search(r"\bcreate-pr-planner\b", body),
            "AC-2 [create-pr]: SKILL.md must carry no bare create-pr-planner token")
        self.assertIsNone(
            re.search(r"\bcreate-pr-verifier\b", body),
            "AC-2 [create-pr]: SKILL.md must carry no bare create-pr-verifier token")

    def test_merge_pr_no_planner_verifier_spawn(self):
        """AC-1/AC-2 [merge-pr]: SKILL.md must not spawn -planner or -verifier."""
        body = read(self.skill_path("merge-pr"))
        self.assertIsNone(
            re.search(r"acs:merge-pr-planner", body),
            "AC-1 [merge-pr]: SKILL.md must not spawn acs:merge-pr-planner subagent")
        self.assertIsNone(
            re.search(r"acs:merge-pr-verifier", body),
            "AC-1 [merge-pr]: SKILL.md must not spawn acs:merge-pr-verifier subagent")
        self.assertIsNone(
            re.search(r"\bmerge-pr-planner\b", body),
            "AC-2 [merge-pr]: SKILL.md must carry no bare merge-pr-planner token")
        self.assertIsNone(
            re.search(r"\bmerge-pr-verifier\b", body),
            "AC-2 [merge-pr]: SKILL.md must carry no bare merge-pr-verifier token")

    def test_create_ticket_no_planner_verifier_spawn(self):
        """AC-1/AC-2 [create-ticket]: SKILL.md must not spawn -planner or -verifier."""
        body = read(self.skill_path("create-ticket"))
        self.assertIsNone(
            re.search(r"acs:create-ticket-planner", body),
            "AC-1 [create-ticket]: SKILL.md must not spawn acs:create-ticket-planner subagent")
        self.assertIsNone(
            re.search(r"acs:create-ticket-verifier", body),
            "AC-1 [create-ticket]: SKILL.md must not spawn acs:create-ticket-verifier subagent")
        self.assertIsNone(
            re.search(r"\bcreate-ticket-planner\b", body),
            "AC-2 [create-ticket]: SKILL.md must carry no bare create-ticket-planner token")
        self.assertIsNone(
            re.search(r"\bcreate-ticket-verifier\b", body),
            "AC-2 [create-ticket]: SKILL.md must carry no bare create-ticket-verifier token")

    def _create_ticket_step_section(self, body, heading):
        """Slice from `heading` up to the next '### ' heading (or EOF)."""
        start = body.index(heading)
        rest = body[start + len(heading):]
        m = re.search(r"\n### ", rest)
        end = start + len(heading) + (m.start() if m else len(rest))
        return body[start:end]

    def test_create_ticket_step1_flags_non_concrete_acceptance_criteria(self):
        """AC-1 [create-ticket, root]: Step 1 must instruct the coordinator
        to flag non-concrete/non-testable acceptance_criteria entries, with
        an illustrative anti-pattern example (MAR-157)."""
        body = read(self.skill_path("create-ticket"))
        section = self._create_ticket_step_section(
            body, "### Step 1 \u2014 Analyze and recommend fields")
        self.assertIsNotNone(
            re.search(r"(?is)(concrete|testable).{0,200}flag|flag.{0,200}(concrete|testable)",
                      section),
            "MAR-157 AC-1: create-ticket SKILL.md Step 1 must instruct the "
            "coordinator to flag acceptance_criteria entries that are not "
            "concrete/testable")
        self.assertIn(
            "works correctly", section,
            "MAR-157 AC-1: Step 1 must include an illustrative anti-pattern "
            "example such as 'works correctly'")

    def test_create_ticket_step1_epic_fanout_ac_concreteness_covered(self):
        """AC-1 [create-ticket, epic fan-out]: the epic child-breakdown
        bullet must reference the same concreteness/testability judgment for
        AC/DoD-shaped child-breakdown text (MAR-157, clarify.py C-2)."""
        body = read(self.skill_path("create-ticket"))
        section = self._create_ticket_step_section(
            body, "### Step 1 \u2014 Analyze and recommend fields")
        fanout_idx = section.index("For epics: proposed child story/task breakdown")
        fanout_and_after = section[fanout_idx:]
        self.assertIsNotNone(
            re.search(r"(?is)(concrete|testable)", fanout_and_after),
            "MAR-157 AC-1: the epic child-breakdown bullet (or its immediate "
            "vicinity) must reference the concreteness/testability judgment "
            "for AC/DoD-shaped child-breakdown text")

    def test_create_ticket_step2_surfaces_flagged_acs_before_finalizing(self):
        """AC-2 [create-ticket]: Step 2 must carry a numbered confirmation
        item that surfaces flagged acceptance_criteria and blocks
        finalization absent explicit user confirmation (MAR-157)."""
        body = read(self.skill_path("create-ticket"))
        section = self._create_ticket_step_section(
            body, "### Step 2 \u2014 User-confirmation gate")
        self.assertIsNotNone(
            re.search(r"(?is)flagged.{0,300}acceptance_criteria|acceptance_criteria.{0,300}flagged",
                      section),
            "MAR-157 AC-2: Step 2 must reference flagged acceptance_criteria entries")
        self.assertIsNotNone(
            re.search(r"(?is)does not finalize.{0,200}confirm|confirm.{0,200}does not finalize"
                      r"|unless.{0,200}confirm|confirm.{0,200}unless", section),
            "MAR-157 AC-2: Step 2 must state the ticket does not finalize "
            "with a flagged entry absent explicit user confirmation")

    def test_create_ticket_names_only_its_own_agents(self):
        """AC-3 [create-ticket, defense-in-depth]: the only create-ticket-<x>
        agent tokens SKILL.md carries are the five roles it owns (ADR-0138) --
        never a planner, executor or verifier."""
        body = read(self.skill_path("create-ticket"))
        tokens = set(re.findall(r"create-ticket-([a-z]+(?:-[a-z]+)?)", body))
        self.assertEqual(
            tokens, {"epic-author", "story-author", "task-author", "bug-author", "reviewer"},
            "SKILL.md must name only its own five roles, found: %r" % (tokens,))

    # ------------------------------------------------------------------ Group 2
    # AC-2: no plan->execute->verify triad instruction in any apply-work SKILL.md.

    def test_apply_skills_no_triad_instruction(self):
        """AC-2: no ASCII-arrow, Unicode-arrow, or prose triad instruction."""
        for skill in ("create-pr", "merge-pr", "create-ticket"):
            body = read(self.skill_path(skill))
            self.assertIsNone(
                re.search(r"plan\s*->\s*execute\s*->\s*verify", body, re.IGNORECASE),
                "AC-2 [%s]: SKILL.md must not contain 'plan -> execute -> verify'" % skill)
            self.assertIsNone(
                re.search(r"plan\s*→\s*execute\s*→\s*verify", body, re.IGNORECASE),
                "AC-2 [%s]: SKILL.md must not contain 'plan → execute → verify'" % skill)
            self.assertIsNone(
                re.search(r"plan to execute to verify", body, re.IGNORECASE),
                "AC-2 [%s]: SKILL.md must not contain 'plan to execute to verify'" % skill)

    # ------------------------------------------------------------------ Group 3
    # AC-1 positive shape: planner and verifier token count must be zero.

    #: The charter each apply skill's coordinator follows inline -- the file
    #: its executor agent used to be.
    #: create-ticket left this set with ADR-0138: it spawns one type author and
    #: a reviewer, and still materializes inline from `references/materialize.md`
    #: (pinned below). breakdown-ticket is inline too, with no reference of its
    #: own: tests/acs/test_breakdown_ticket.py pins it.
    APPLY_REFERENCES = {"create-pr": "publish.md",
                        "merge-pr": "merge.md"}

    def test_create_ticket_spawns_one_type_author_then_the_reviewer(self):
        """ADR-0138: the draft is written by the chosen type's author and judged
        by the reviewer; materialization stays the coordinator's, inline."""
        body = read(self.skill_path("create-ticket"))
        for role in ("epic-author", "story-author", "task-author", "bug-author", "reviewer"):
            self.assertIn("`context.agents.%s`" % role, body, role)
            self.assertTrue(os.path.isfile(os.path.join(
                PLUGIN, "agents", "create-ticket-%s.md" % role)), role)
        self.assertIn("ONE author per run", body)
        self.assertIn("At most **2 iterations**", body)
        self.assertIn("references/materialize.md", body)
        self.assertRegex(body, r"(?i)\binline\b")
        ref = read(os.path.join(PLUGIN, "skills", "create-ticket", "references",
                                "materialize.md"))
        for wire in ("<task", "<result", "FINAL message", "share no memory"):
            self.assertNotIn(wire, ref)

    def test_apply_skills_spawn_no_subagent_and_follow_their_reference(self):
        """AC-1, tightened: planner, verifier AND executor counts are zero --
        these skills spawn no subagent at all -- the SKILL.md says so, and it
        points at the reference whose steps the coordinator runs inline."""
        for skill, reference in sorted(self.APPLY_REFERENCES.items()):
            with self.subTest(skill=skill):
                body = read(self.skill_path(skill))
                for role in ("planner", "verifier", "executor"):
                    self.assertEqual(
                        len(re.findall(r"\b%s-%s\b" % (skill, role), body)), 0,
                        "AC-1 [%s]: SKILL.md must have 0 occurrences of %s-%s"
                        % (skill, skill, role))
                self.assertRegex(body, r"(?i)spawn no subagent",
                                 "[%s]: SKILL.md must say it spawns no subagent" % skill)
                self.assertIn("references/%s" % reference, body,
                              "[%s]: SKILL.md must point at the reference it follows "
                              "inline" % skill)
                self.assertRegex(body, r"(?i)\binline\b")
                self.assertTrue(os.path.isfile(os.path.join(
                    PLUGIN, "skills", skill, "references", reference)))
                self.assertFalse(glob.glob(os.path.join(PLUGIN, "agents", "%s-*.md" % skill)),
                                 "[%s]: an inline skill owns no agent file" % skill)
                ref = read(os.path.join(PLUGIN, "skills", skill, "references", reference))
                for wire in ("<task", "<result", "FINAL message", "share no memory"):
                    self.assertNotIn(wire, ref,
                                     "[%s]: references/%s is followed inline and "
                                     "carries no subagent wire format (%r)"
                                     % (skill, reference, wire))

    # ------------------------------------------------------------------ Group 4
    # AC-3: no lane keyword co-occurs with a planner/verifier spawn in any apply
    # SKILL.md — no lane must conditionally re-introduce the triad.

    def test_apply_skills_no_lane_conditional_triad(self):
        """AC-3: no lane keyword co-occurs within 500 chars of a planner/verifier spawn."""
        for skill in ("create-pr", "merge-pr", "create-ticket"):
            body = read(self.skill_path(skill))
            for lane in ("TRIVIAL", "SMALL", "STANDARD", "COMPLEX"):
                self.assertIsNone(
                    re.search(
                        r"(?s)" + lane + r".{0,500}acs:" + skill + r"-(planner|verifier)"
                        + r"|acs:" + skill + r"-(planner|verifier).{0,500}" + lane,
                        body),
                    "AC-3 [%s]: lane '%s' must not co-occur with planner/verifier spawn"
                    % (skill, lane))

    # ------------------------------------------------------------------ Group 5
    # AC-4: load-bearing step tokens and post-hook references survive the inline
    # rewrite in each apply-work SKILL.md.

    def test_apply_skills_preserved_load_bearing_steps(self):
        """AC-4: canonical states keys and post-hook references must survive."""
        # create-pr: states.pr nested object plus post-hook
        create_pr_body = read_skill_contract("create-pr")
        self.assertIsNotNone(
            re.search(r'"states"\s*:\s*\{\s*"pr"\s*:', create_pr_body),
            "AC-4 [create-pr]: Finish must declare the canonical states.pr object")
        self.assertIn('"number"', create_pr_body,
                      "AC-4 [create-pr]: states.pr.number field must survive")
        self.assertIn('"url"', create_pr_body,
                      "AC-4 [create-pr]: states.pr.url field must survive")
        self.assertIn('"branch"', create_pr_body,
                      "AC-4 [create-pr]: states.pr.branch field must survive")
        self.assertIn('"base"', create_pr_body,
                      "AC-4 [create-pr]: states.pr.base field must survive")
        self.assertIn('post-create-pr.py" --result-file', create_pr_body,
                      "AC-4 [create-pr]: the finish transition must survive inline rewrite")

        # merge-pr: canonical key set plus post-hook
        merge_pr_body = read(self.skill_path("merge-pr"))
        self.assertIn("merged", merge_pr_body,
                      "AC-4 [merge-pr]: Finish must name states.merged key")
        self.assertIn("merge_strategy", merge_pr_body,
                      "AC-4 [merge-pr]: Finish must name states.merge_strategy key")
        self.assertIn("readiness", merge_pr_body,
                      "AC-4 [merge-pr]: Finish must name states.readiness key")
        self.assertIn('post-merge-pr.py" --result-file', merge_pr_body,
                      "AC-4 [merge-pr]: post-hook reference must survive")

        # create-ticket: canonical key set plus confirmation-gate tokens and post-hook
        create_ticket_body = read(self.skill_path("create-ticket"))
        self.assertIn("ticket_id", create_ticket_body,
                      "AC-4 [create-ticket]: Finish must name states.ticket_id key")
        self.assertIn("type", create_ticket_body,
                      "AC-4 [create-ticket]: Finish must name states.type key")
        # ADR-0139: a ticket carries no design flag, so neither the Finish
        # states nor the confirmation gate name one.
        self.assertNotIn("needs_design", create_ticket_body,
                         "ADR-0139 [create-ticket]: no states.needs_design key, no design "
                         "flag at the confirmation gate")
        self.assertIn("children", create_ticket_body,
                      "AC-4 [create-ticket]: Finish must name states.children key")
        self.assertIn("prd_trace", create_ticket_body,
                      "AC-4 [create-ticket]: Finish must name states.prd_trace key")
        self.assertIn('post-create-ticket.py" --result-file', create_ticket_body,
                      "AC-4 [create-ticket]: post-hook reference must survive")
        # ADR-0095 retired the size/stakes/lane axes, so the confirmation gate no
        # longer has them to confirm. What it still owes is the gate itself and
        # the items that remain behind it -- asserting the gate, not the fields,
        # is what this always meant to pin.
        self.assertIn("USER CONFIRMATION", create_ticket_body,
                      "AC-4 [create-ticket]: the user-confirmation gate must survive")
        self.assertIn("docs_only", create_ticket_body,
                      "AC-4 [create-ticket]: docs_only is still confirmed at the gate")
        for retired in ('"size"', '"stakes"', '"lane"', "derive_lane"):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, create_ticket_body,
                                 "%s was retired by ADR-0095; a ticket carries no rigor "
                                 "axes and the delivery path is judged from the plan"
                                 % retired)

    # ------------------------------------------------------------------ Group 6
    # AC-6: the authoring skills still reference their executor and verifier.
    # ADR-0092 removed every authoring skill's planner (the deliverable IS the
    # plan), so the pair is what each of them must still name — and no planner
    # reference may survive in their prose.

    def test_authoring_skills_still_reference_executor_and_verifier(self):
        """AC-6: workflow/product skills must still reference the subagents
        they own -- every role EXPECTED_AGENTS names for them, by its
        namespaced agent name -- and never a generic executor/verifier."""
        for skill in ("create-impl-plan", "create-prd", "docs-sync",
                      "create-tech-design", "create-architecture",
                      "create-data-design", "create-flows"):
            body = read(self.skill_path(skill))
            self.assertIsNone(
                re.search(r"acs:" + skill + r"-(?:executor|verifier)\b", body),
                "AC-6 [%s]: must not reference a generic executor/verifier" % skill)
            for role in EXPECTED_AGENTS[skill]:
                self.assertIsNotNone(
                    re.search(r"acs:" + re.escape(skill) + r"-" + re.escape(role) + r"\b", body),
                    "AC-6 [%s]: must still reference acs:%s-%s" % (skill, skill, role))

    def test_code_references_its_only_agent(self):
        """/acs:code owns ONE agent now. The planner left with the plan phase
        (ADR-0092) and the verifier left with the review (§3.5), so naming
        either would name a file that is not there. The one that remains is
        named for what it does: the implementer."""
        body = read_skill_contract("code")
        self.assertNotIn("acs:code-planner", body)
        self.assertNotIn("acs:code-verifier", body)
        self.assertNotIn("acs:code-executor", body)
        self.assertIsNotNone(re.search(r"acs:code-implementer\b", body),
                             "[code]: must reference acs:code-implementer")

    # ------------------------------------------------------------------ Group 7
    # AC-7: requirements docs updated to reflect inline shape.

    def test_skills_md_apply_skills_no_triad_in_subagents(self):
        """AC-7: skills.md must not list planner for apply skills and must carry
        an inline/apply-work carve-out token.

        Sliced by SECTION rather than by proximity: the `## N. /<skill>`
        heading is what says whose Subagents line a given sentence is, and a
        character window around a mere MENTION of an apply skill is not. The
        window read `/code`'s own "ships **no planner**" line as `create-ticket`'s
        once the epic-brake pointer moved within 500 characters of it."""
        body = read(self.doc_path("docs", "requirements", "functional", "skills.md"))
        headings = [m.start() for m in re.finditer(r"(?m)^## ", body)] + [len(body)]
        for skill in ("create-pr", "merge-pr", "create-ticket"):
            found = False
            for start, end in zip(headings, headings[1:]):
                title = body[start:body.index("\n", start)]
                if re.search(r"`?/(acs:)?%s`?\b" % re.escape(skill), title):
                    found = True
                    section_body = body[start:end]
                    with self.subTest(skill=skill):
                        self.assertIsNone(
                            re.search(r"(?s)Subagents.{0,300}planner", section_body),
                            "AC-7: /%s's Subagents must not list a planner" % skill)
            self.assertTrue(found, "skills.md must have a section for /%s" % skill)
        self.assertIsNotNone(
            re.search(r"(?i)(inline|deterministic.inline|apply.work)", body),
            "AC-7: skills.md must carry an inline/apply-work carve-out token")

    def test_reflection_md_no_all_skills_triad_claim(self):
        """AC-7: reflection.md must not describe apply skills as running their own
        planner+verifier triad, and must carry a carve-out or drop the
        unconditional all-skills triad claim."""
        body = read(self.doc_path("docs", "requirements", "functional", "reflection.md"))
        self.assertIsNone(
            re.search(
                r"(?s)(create-pr|merge-pr|create-ticket).{0,300}planner.{0,300}verifier",
                body),
            "AC-7: reflection.md must not describe apply skills as running "
            "planner+verifier")
        unconditional = re.search(
            r"Every workflow skill MUST apply the Reflection pattern", body)
        carve_out = re.search(
            r"(?i)(apply.work|create-pr.*inline|inline.*create-pr)", body)
        self.assertTrue(
            unconditional is None or carve_out is not None,
            "AC-7: reflection.md must either drop the all-skills triad claim or "
            "carry an apply-work carve-out")


class TestCreatePrConventionWiring(unittest.TestCase):
    """MAR-72 spec 02: pin the deterministic-render + pre-open self-check
    wiring in plugins/acs/skills/create-pr/SKILL.md. Additive only — no
    existing assertion in this file is modified. Written TDD-first (RED
    before Spec 02's SKILL.md edit lands)."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def test_helper_referenced_by_name(self):
        """AC-1/AC-2: create-pr/SKILL.md references pr-conventions.py by name."""
        body = read(self.skill_path("create-pr"))
        self.assertIn("pr-conventions.py", body,
                      "create-pr/SKILL.md must reference pr-conventions.py")

    def test_the_title_is_written_directly(self):
        """The PR title is free text the author writes, so there is no renderer:
        the helper offers only the pre-open body check, and no `formats.pr_title`
        remains for a skill to name."""
        body = read(self.skill_path("create-pr"))
        self.assertNotIn("render-title", body)
        self.assertNotIn("pr_title", body)

    def test_pre_open_self_check_present_and_blocks_or_retries(self):
        """AC-2: the check subcommand is present, and a mismatch blocks/retries."""
        body = read(self.skill_path("create-pr"))
        self.assertIsNotNone(
            re.search(r'pr-conventions\.py"?\s+check\b', body),
            "AC-2 [create-pr]: pre-open self-check (check subcommand) must be present")
        self.assertIsNotNone(
            re.search(r"(?s)check\b.{0,600}(blocks|retries)|(blocks|retries).{0,600}check\b", body,
                      re.IGNORECASE),
            "AC-2 [create-pr]: a check mismatch must block or retry, within a bounded window")

    def test_self_check_is_deterministic_cli_not_subagent(self):
        """No-regression belt-and-suspenders: the new self-check step introduces
        no subagent-spawn phrasing (duplicates, locally, the invariant
        test_create_pr_no_planner_verifier_spawn already pins file-wide)."""
        body = read(self.skill_path("create-pr"))
        self.assertIsNone(re.search(r"acs:create-pr-planner", body))
        self.assertIsNone(re.search(r"acs:create-pr-verifier", body))
        self.assertIsNone(re.search(r"\bcreate-pr-planner\b", body))
        self.assertIsNone(re.search(r"\bcreate-pr-verifier\b", body))

    def test_no_regression_guards(self):
        """AC-5: ACS label, base-branch detection, states.pr record,
        the finish transition, and tracker-sync invocations all survive."""
        body = read(self.skill_path("create-pr"))
        # ADR-0141: the skill names the outcomes, not the commands.
        self.assertIn("Label it `ACS`", body,
                      "AC-5 [create-pr]: the ACS label must survive")
        self.assertIn("against the default branch", body,
                      "AC-5 [create-pr]: the PR must target the default branch")
        self.assertIsNotNone(
            re.search(r'"states"\s*:\s*\{\s*"pr"\s*:', body),
            "AC-5 [create-pr]: states.pr object must survive")
        self.assertIn('"number"', body)
        self.assertIn('"url"', body)
        self.assertIn('"branch"', body)
        self.assertIn('"base"', body)
        self.assertIn('post-create-pr.py" --result-file', body,
                      "AC-5 [create-pr]: the finish transition must survive")
        self.assertIn("/issues/<external.key>/comments", read_skill_contract("create-pr"),
                      "AC-5 [create-pr]: github tracker-sync invocation must survive")
        self.assertNotIn("acli", body,
                         "AC-5 [create-pr]: Jira is removed; gh is the only tracker transport")

    def test_the_pre_open_check_verifies_what_ci_checks(self):
        """ADR-0106: CI checks only that the description names its ticket, so
        the pre-open self-check takes the body and the prefix and nothing else.
        It used to pass --pr-title-format, pinned by MAR-80 spec 03 to the same
        settings.formats.pr_title that render-title uses; the title is no longer
        a CI rule, so there is nothing left for the check to match it against."""
        body = read(self.skill_path("create-pr"))
        self.assertRegex(body, r"pr-conventions\.py\" check \\\n\s*--body-file \S+ "
                               r"--ticket-prefix <settings\.ticket_prefix>")
        for retired in ("--pr-title-format", "--require-label", "--sections"):
            self.assertNotIn(retired, body)

    def test_r4_closes_linkage_fence_untouched(self):
        """MAR-80 R4 fence: the Closes #{external_key} body-fill mechanism
        (MAR-75) is a separate mechanism from title rendering and must not be
        touched by spec 03's wiring."""
        body = read(self.skill_path("create-pr"))
        self.assertIn("Closes #{external_key}", body,
                      "R4 fence: Closes #{external_key} bullet must survive untouched")
        self.assertIn("GitHub-native issue link", body,
                      "R4 fence: GitHub-native issue link mechanism must survive untouched")


class TestProductSkillConventionWiring(unittest.TestCase):
    """ADR-0127: the product skills no longer deliver anything themselves.

    MAR-72 spec 03 pinned a deterministic PR render and pre-open self-check
    in /acs:create-prd and /acs:create-architecture, because each minted a
    delivery ticket, committed on its own branch and opened its own docs-only
    PR. Only /acs:create-pr commits now: both skills run ticketless, leave
    their documents as uncommitted changes listed in `states.files`, and point
    at /acs:create-pr with a prompt -- it takes a ticket id or a prompt, and
    has no docs-only mode. These pins hold that shape so the old
    delivery machinery cannot creep back in through prose."""

    SKILLS = ("create-prd", "create-architecture")

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def test_no_delivery_machinery_remains(self):
        """No branch, commit, push, PR or delivery-ticket step in either skill."""
        for skill in self.SKILLS:
            body = read_skill_contract(skill)
            for retired in ("gh pr create", "gh label create", "git push",
                            "git commit", "git add", "git checkout -b",
                            "git switch -c", "pr-conventions.py", "--allocate",
                            "delivery-pr.md", "render-title", "settings.formats"):
                self.assertNotIn(retired, body, "%s: %s" % (skill, retired))

    def test_delivery_reference_is_gone(self):
        """The shared delivery-PR reference had no reader left, so it went."""
        self.assertFalse(os.path.exists(os.path.join(
            PLUGIN, "skills", "create-prd", "references", "delivery-pr.md")))

    def test_ticketless_start(self):
        """`step start` with the invocation's arguments and no ticket."""
        for skill in self.SKILLS:
            body = read_skill_contract(skill)
            self.assertIn('acs.py" step start --step %s --args "$ARGUMENTS"' % skill,
                          body, skill)
            self.assertNotIn("--ticket <", body, skill)

    def test_no_regression_create_prd(self):
        body = read_skill_contract("create-prd")
        self.assertIn('"files": ["docs/product/prd.md", "docs/product/features/wishlist/prd.md"]',
                      body)
        self.assertIn("uncommitted changes", body)
        self.assertIn("/acs:create-pr", body)
        self.assertIn('/acs:create-pr "', body)
        self.assertNotIn("--docs", body)
        self.assertNotIn("docs-only mode", body)
        self.assertNotIn('"pr":', body)

    def test_no_regression_create_architecture(self):
        body = read_skill_contract("create-architecture")
        self.assertIn('names): `architecture` and `files`', body)
        self.assertIn("uncommitted changes", body)
        self.assertIn("/acs:create-pr", body)
        self.assertIn('/acs:create-pr "', body)
        self.assertNotIn("--docs", body)
        self.assertNotIn("docs-only mode", body)
        self.assertNotIn('"pr":', body)
        # The clean-tree requirement belonged to the branch it was cut for.
        self.assertNotIn("git status --porcelain", body)
        self.assertNotIn("--ticket <delivery-ticket>", body)


#: `${CLAUDE_PLUGIN_ROOT}/skills/<skill>/references/<file>.md` as a SKILL.md
#: writes it — the one spelling that resolves wherever the plugin is installed.
_REFERENCE_POINTER = re.compile(
    r"\$\{CLAUDE_PLUGIN_ROOT\}/skills/([a-z0-9-]+)/references/([A-Za-z0-9_.-]+\.md)")


def read_skill_contract(name):
    """A skill's full contract text: its SKILL.md, its own `references/*.md`,
    and every reference it POINTS AT in another skill's directory.

    Two splits drove this. /acs:code first moved its conditional lane-change
    branches into `references/` under progressive disclosure. ADR-0095 then
    split /acs:code into four delivery-path legs that SHARE one protocol: each
    leg's SKILL.md carries only what makes that path different and points at
    `skills/code/references/` for the rest. A leg's contract is therefore
    spread across two directories, and a reader that only globbed its own would
    conclude every shared rule had been deleted.

    Following the pointers rather than hard-coding the layout is what keeps
    these pins honest: the assertions below say what a SKILL SAYS, never which
    file says it, so the layout stays free to change and a rule that genuinely
    vanishes still fails. Own references come first in sorted order, then
    pointed-at ones in first-mention order; each moved section stays contiguous,
    so proximity assertions still measure what they always did.
    """
    base = os.path.join(PLUGIN, "skills", name)
    own = read(os.path.join(base, "SKILL.md"))
    parts = [own]
    parts.extend(read(p) for p in
                 sorted(glob.glob(os.path.join(base, "references", "*.md"))))
    seen = set()
    for skill, filename in _REFERENCE_POINTER.findall(own):
        if skill == name:
            continue  # already globbed above
        pointed = os.path.join(PLUGIN, "skills", skill, "references", filename)
        if pointed in seen or not os.path.isfile(pointed):
            continue
        seen.add(pointed)
        parts.append(read(pointed))
    return "\n".join(parts)
class TestStageReintroduction(unittest.TestCase):
    """MAR-57 Spec 03 originally pinned the stage re-introduction contract in
    create-spec/SKILL.md and its cross-reference in code/SKILL.md (step g,
    'Stage re-introduction'). MAR-156 deletes create-spec outright and removes
    step g entirely (no stub): under the universal fold there is no more
    fold-boundary to cross, since every lane already folds. This class now
    keeps only the two assertions unrelated to step g / create-spec content."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def _code_body(self):
        return read_skill_contract("code")

    # --- ADR-0095 retired the axis guard along with the axes it guarded ---

    def test_no_axis_guard_survives_in_the_code_contract(self):
        """`guard_axes` clamped a size/stakes proposal so no unattended path
        could lower a confirmed axis. ADR-0095 removed the axes, so the guard
        has nothing to clamp and its absence is the contract now. A mention
        that came back would mean the axes came back with it."""
        body = self._code_body()
        for token in ("guard_axes", "escalate_lane", "derive_lane", "verify_depth"):
            with self.subTest(symbol=token):
                self.assertNotIn(token, body,
                                 "%s was retired by ADR-0095; the delivery path is "
                                 "judged once from the plan, not derived or clamped "
                                 "per run" % token)

    # --- AC-3: no automatic-downgrade code path exists in either SKILL ---

    def test_no_automatic_downgrade_path_in_code_skill(self):
        """AC-3: code/SKILL.md must NOT describe an automatic de-escalation or
        downgrade path (outside of the out-of-scope / negative-guarantee note).
        Assertive phrases (e.g. 'will automatically lower the lane') must be absent;
        negating phrases (e.g. 'never lowered', 'no automatic path lowers') are
        the negative-guarantee language and are acceptable."""
        body = self._code_body()
        # Detect assertive automatic-downgrade phrases: patterns where the automatic
        # downgrade is affirmed, not denied.  We exclude lines containing 'never',
        # 'not', 'no automatic' etc. that express the negative guarantee itself.
        # Strategy: search for matches, then verify none is assertive (not negated).
        matches = list(re.finditer(
            r"(?i)(automatic(ally)?.{0,50}(lower.{0,20}lane|de.escalat|downgrad)|"
            r"(lower.{0,20}lane|de.escalat|downgrad).{0,50}automatic)",
            body))
        for m in matches:
            # Allow matches that are explicitly negated (part of the safety contract)
            surrounding = body[max(0, m.start()-30):m.end()+10]
            if re.search(r"(?i)(never|not|no |cannot|must not|does not)", surrounding):
                continue  # this is a negating / negative-guarantee statement
            self.fail(
                "code/SKILL.md describes an automatic downgrade path outside of a "
                "negating context (AC-3 negative guarantee). Found: %r" % m.group(0))


class TestGeneralizedFold(unittest.TestCase):
    """MAR-156 Task 02 (AC-2, AC-3, AC-7, AC-8): the fold generalizes to every
    lane (no lane qualifier survives), step g's create-spec triad spawn
    reference is fully gone, and the plan planner's Charter
    states the dual-mode intake + carries the migrated spec-simplicity gate.
    The skills-independence refactor moved the fold and that planner out of
    /acs:code into /acs:create-impl-plan; the contracts are unchanged, only
    their file is."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def agent_path(self, name):
        return os.path.join(PLUGIN, "agents", name)

    def _code_body(self):
        # What the skill SAYS: the plan's shape moved to `references/` under
        # progressive disclosure, so the fold's obligations are read there too.
        return read_skill_contract("create-impl-plan")

    def _planner_body(self):
        # the plan charter is the planner's survey
        return read(self.agent_path("create-impl-plan-planner.md"))

    def test_the_fold_has_no_activating_condition_left_to_qualify(self):
        """AC-2 reached its limit: the fold generalized from TRIVIAL/SMALL to
        every lane, then to every run. 3.2 finished the journey -- the plan IS
        the spec content, unconditionally, so there is no `specs/`-absent
        trigger and nothing a lane could qualify."""
        body = self._code_body()
        self.assertIn("**The plan IS the spec content.**", body)
        self.assertNotRegex(
            body, r"specs/.{0,40}(absent or empty|empty or absent)",
            "there is no activating condition any more: the fold is not a "
            "mode the plan enters, it is what a plan is")
        self.assertNotRegex(
            body, r"(?i)TRIVIAL.{0,10}(or|/).{0,10}SMALL lanes? with no specs")

    def test_the_two_obligations_the_fold_carried_survive(self):
        """The mandatory VERBATIM clauses went with the template -- a plan
        that had to recite a sentence to be approved was graded on its shape.
        What they were protecting did not go: both obligations are stated as
        obligations, and the coverage half is checked mechanically."""
        body = re.sub(r"\s+", " ", self._code_body())
        self.assertIn(
            "every `requirements.acceptance_criteria` entry maps to at least one "
            "test the plan will write", body)
        self.assertIn("`settings.tests.coverage` is stated explicitly", body)
        self.assertNotIn(
            "no separate /acs:create-spec invocation and no separate "
            "create-spec planner subagent", body,
            "the verbatim-recitation clause is retired with the template")

    def test_no_subagent_spawn_reference_to_create_spec_triad(self):
        """AC-7: code/SKILL.md contains no subagent-spawn reference to
        acs:create-spec-planner/-executor/-verifier anywhere (step g deleted)."""
        body = self._code_body()
        for token in ("acs:create-spec-planner", "acs:create-spec-executor",
                      "acs:create-spec-verifier"):
            self.assertNotIn(token, body,
                             "code/SKILL.md must not reference %r (MAR-156 AC-7 "
                             "— step g deleted, create-spec no longer exists)" % token)

    def test_planner_charter_states_dual_mode_not_always_verified(self):
        """AC-2/AC-8: code-planner.md Charter step 1 no longer states specs
        arrive already verified unconditionally, and DOES state the
        dual-mode (existing-specs-read vs. self-author) behavior."""
        body = self._planner_body()
        self.assertNotIn(
            "The specs arrive\n   already verified", body,
            "code-planner.md must not retain the unconditional 'specs arrive "
            "already verified' claim (MAR-156 AC-2/AC-8)")
        self.assertIsNotNone(
            re.search(r"(?i)already has content.{0,400}absent or empty|"
                      r"absent or empty.{0,400}already has content",
                      body, re.DOTALL),
            "code-planner.md Charter step 1 must state the dual-mode contract "
            "(specs/ already has content vs. absent/empty) (MAR-156 AC-2/AC-8)")

    def test_planner_charter_carries_migrated_spec_simplicity_gate(self):
        """C-5: code-planner.md contains the migrated spec-simplicity-gate
        clause (materially simpler, same acceptance criteria, surfaced via
        <questions> rather than blocked)."""
        body = re.sub(r"\s+", " ", self._planner_body())
        self.assertIsNotNone(
            re.search(r"(?i)materially.{0,120}simpler.{0,400}same acceptance criteria|"
                      r"same acceptance criteria.{0,400}materially.{0,120}simpler",
                      body),
            "code-planner.md must co-locate 'materially simpler' and 'same "
            "acceptance criteria' (MAR-156 C-5)")
        self.assertIsNotNone(
            re.search(r"(?i)<questions>.{0,200}(surface|decision)|"
                      r"(surface|decision).{0,200}<questions>",
                      body),
            "code-planner.md must state the gate surfaces via <questions> for "
            "a decision, never blocks (MAR-156 C-5)")
class TestAdr0042D3Section(unittest.TestCase):
    """MAR-108 (AC-6): pin the additive D3 section appended to
    docs/architecture/adr/0042-dynamic-mid-flight-lane-correctness.md. The ADR's own text
    defers D3 (:21-23); this class asserts the deferred section now exists."""

    def _adr_path(self):
        return os.path.join(REPO_ROOT, "docs", "architecture", "adr",
                            "0042-dynamic-mid-flight-lane-correctness.md")

    def _adr_body(self):
        return read(self._adr_path())

    def test_adr_0042_has_d3_heading_naming_writer_and_decision(self):
        """AC-6: docs/architecture/adr/0042 must contain a '### D3' heading naming
        confirm_deescalation and the boundary-only/user-confirmed decision."""
        body = self._adr_body()
        self.assertIsNotNone(
            re.search(r"(?i)### D3.{0,400}confirm_deescalation.{0,300}"
                      r"(boundary.only|user.confirmed)|"
                      r"### D3.{0,400}(boundary.only|user.confirmed).{0,300}"
                      r"confirm_deescalation",
                      body, re.DOTALL),
            "docs/architecture/adr/0042 must contain a '### D3' heading naming "
            "confirm_deescalation and the boundary-only/user-confirmed "
            "decision (MAR-108 AC-6)")

    def test_adr_0042_d3_records_unreachable_without_resolved_clarify_ref(self):
        """AC-6: the D3 section must state the writer is unreachable without
        a resolved clarify_ref (the negative-guarantee statement)."""
        body = self._adr_body()
        d3_start = body.find("### D3")
        self.assertGreater(d3_start, -1, "### D3 heading must exist")
        d3_section = body[d3_start:]
        self.assertIsNotNone(
            re.search(r"(?i)unreachable.{0,60}(without|resolved).{0,60}"
                      r"clarify_ref|"
                      r"clarify_ref.{0,120}unreachable",
                      d3_section, re.DOTALL),
            "docs/architecture/adr/0042 D3 section must state confirm_deescalation is "
            "unreachable without a resolved clarify_ref (MAR-108 AC-6)")


class TestDeliveryPathStatementDocs(unittest.TestCase):
    """The three architecture/requirements docs that describe how rigor is
    chosen must describe the mechanism that exists.

    MAR-108 (AC-6) pinned the opposite wording here: each doc had to carry
    "never *automatically* downward" plus the user-confirmed de-escalation
    exception, because a lane could move mid-run and the docs had to say which
    directions were reachable by which actor. ADR-0095 removed the movement,
    so both halves of that sentence are now false — and a doc that still
    carried them would send a reader looking for `confirm_deescalation`.

    What replaces it is the property that makes the direction question moot:
    the path is judged once and is never re-judged."""

    DOCS = {
        "docs/architecture/hld/overview.md": ("docs", "architecture", "hld",
                                              "overview.md"),
        "docs/architecture/hld/c4-component.md": ("docs", "architecture", "hld",
                                                  "c4-component.md"),
        "docs/requirements/functional/reflection.md": ("docs", "requirements",
                                                       "functional",
                                                       "reflection.md"),
    }

    def _body(self, parts):
        return re.sub(r"\s+", " ", read(os.path.join(REPO_ROOT, *parts)))

    def test_each_doc_states_the_path_is_judged_once(self):
        for label, parts in self.DOCS.items():
            with self.subTest(doc=label):
                self.assertRegex(
                    self._body(parts),
                    r"(?i)judged once|judged onto one|never moves mid-run|"
                    r"never move mid-run|refuses to move a ticket already",
                    "%s must state the delivery path is judged once" % label)

    def test_no_doc_still_promises_a_de_escalation_path(self):
        """`confirm_deescalation` is gone; naming it as a live escape hatch
        would be a pointer at nothing."""
        for label, parts in self.DOCS.items():
            body = self._body(parts)
            for m in re.finditer(r"confirm_deescalation", body):
                window = body[max(0, m.start() - 300):m.end() + 300]
                with self.subTest(doc=label):
                    self.assertRegex(
                        window, r"(?i)retired|no longer|all three are|used to|"
                                r"existed to|ADR-0095",
                        "%s names confirm_deescalation as if it still "
                        "exists" % label)

    def test_no_doc_still_states_the_directional_invariant(self):
        """"never automatically downward" only says something while something
        can move at all."""
        for label, parts in self.DOCS.items():
            with self.subTest(doc=label):
                self.assertNotRegex(
                    self._body(parts),
                    r"(?i)never.{0,20}automatically.{0,20}downward",
                    "%s still states the retired directional invariant" % label)


class TestDeliveryPathContract(unittest.TestCase):
    """ADR-0095 replacing MAR-57 Spec 04: pin the delivery-path contract in
    docs/requirements/functional/skills.md.

    MAR-57's contract stood here — exactly three escalation triggers (a)/(b)/(c),
    upward-only raises, `derive_lane` as the single routing authority, a
    monotone verify ceiling, and a de-escalation path that no unattended code
    could take. Every one of those pins described machinery that existed to
    make a rigor decision SAFE to change mid-run.

    ADR-0095 removed the need for it by moving the decision: rigor is judged
    once, from the work itself, and recorded. v0.5.0 moved WHERE: the judge is
    `/acs:create-impl-plan` and the record is the plan's own `## Contract`
    block, not a `delivery:` block in the workflow and not a second copy on
    `run.json` — one artifact, written once, read by everything downstream.
    So what is pinned now is the single judgement and the things that keep it
    single — the record, the refusal to re-judge, and what catches a wrong
    call — plus the absence of the machinery, because a doc that still
    described the triggers would send a reader looking for helpers that are
    gone."""

    def _body(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional",
                                 "skills.md"))

    def _norm(self):
        """Whitespace-collapsed, so a phrase that happens to wrap across two
        source lines still matches as one substring."""
        return re.sub(r"\s+", " ", self._body())

    def test_the_path_is_judged_once_from_the_plan(self):
        self.assertIsNotNone(
            re.search(r"(?i)judged onto ONE delivery path", self._norm()),
            "skills.md must state the run is judged onto one delivery path")
        self.assertIsNotNone(
            re.search(r"(?i)`/create-impl-plan` judges the path from\b.{0,200}"
                      r"records it in the plan", self._norm()),
            "skills.md must say /create-impl-plan judges the path and records "
            "it in the plan")

    def test_the_four_paths_are_named(self):
        body = self._norm()
        for path in ("trivial", "small", "standard", "complex"):
            with self.subTest(path=path):
                self.assertIn("`%s`" % path, body)

    def test_the_judgement_is_recorded_and_re_judging_is_refused(self):
        body = self._norm()
        self.assertIn("delivery_path", body)
        self.assertIsNotNone(
            re.search(r"(?i)`## Contract` block", body),
            "skills.md must name the plan's `## Contract` block as the record")
        self.assertIsNotNone(
            re.search(r"(?i)written once and never re-judged", body),
            "skills.md must state the recorded path is never re-judged")
        self.assertIsNotNone(
            re.search(r"(?i)a path passed as an argument is refused", body),
            "skills.md must state a hand-passed path is refused")

    def test_a_wrong_judgement_is_caught_by_the_review_not_a_trigger(self):
        body = self._norm()
        self.assertIsNotNone(
            re.search(r"(?i)`stop_reason: needs_input` rather than behaving like "
                      r"another leg", body),
            "skills.md must say a leg that disagrees with the path says so "
            "rather than acting like another leg")
        self.assertIn("plan_superseded", body)
        self.assertIsNotNone(
            re.search(r"(?i)remedy is a replan", body),
            "skills.md must state the remedy is a replan, not a re-route")

    def test_the_cost_of_the_change_is_stated_rather_than_hidden(self):
        """A design record that only lists what improved is not a record. The
        thing given up is that rigor can no longer RISE mid-run."""
        self.assertIsNotNone(
            re.search(r"(?i)rigor can no longer RISE mid-run", self._norm()),
            "skills.md must state what the change gives up")

    def test_no_retired_helper_is_still_presented_as_live(self):
        """Naming one in a sentence that says it is gone is fine; the guard is
        that no retired helper appears without that context."""
        body = self._norm()
        for helper in ("derive_lane", "verify_depth", "escalate_lane",
                       "guard_axes", "confirm_deescalation",
                       "VERIFY_ITERATION_CAP"):
            with self.subTest(helper=helper):
                for m in re.finditer(re.escape(helper), body):
                    window = body[max(0, m.start() - 400):m.end() + 400]
                    self.assertRegex(
                        window, r"(?i)retired|no longer|used to|went with|"
                                r"There is no|replaces|ADR-0095",
                        "%s is named as if it still exists: %r"
                        % (helper, window[:200]))

    def test_the_ticket_carries_no_rigor_axis(self):
        self.assertIsNotNone(
            re.search(r"(?i)`ticket\.json` therefore carries no `size`, "
                      r"`stakes` or `lane` field", self._norm()),
            "skills.md must state the ticket schema has no rigor axis")

    def test_apply_tier_inlining_is_still_stated_unchanged(self):
        """The one MAR-57 sibling claim that survives: MAR-60 was never part of
        the lane machinery, so retiring it would have lost a true statement."""
        self.assertIsNotNone(
            re.search(r"(?i)(MAR.60|apply.tier).{0,300}(unchanged|unaffected)|"
                      r"(unchanged|unaffected).{0,300}(MAR.60|apply.tier)",
                      self._norm()),
            "skills.md must still state apply-tier inlining (MAR-60) is unchanged")


class TestAdr0042D4Section(unittest.TestCase):
    """MAR-107 (AC-5): pin the additive D4 section appended to
    docs/architecture/adr/0042-dynamic-mid-flight-lane-correctness.md. The ADR's own text
    defers D4 (:22-23); this class asserts the deferred section now exists."""

    def _adr_path(self):
        return os.path.join(REPO_ROOT, "docs", "architecture", "adr",
                            "0042-dynamic-mid-flight-lane-correctness.md")

    def _adr_body(self):
        return read(self._adr_path())

    def test_adr_0042_has_d4_heading_naming_reselection_and_stage_reentry(self):
        """AC-5: docs/architecture/adr/0042 must contain a '### D4' heading naming
        verify_depth re-selection and stage re-entry."""
        body = self._adr_body()
        self.assertIsNotNone(
            re.search(r"(?i)### D4.{0,120}(verify_depth|re.selection).{0,120}"
                      r"(stage.re.entry|re.introduc)",
                      body, re.DOTALL),
            "docs/architecture/adr/0042 must contain a '### D4' heading naming "
            "verify_depth re-selection and stage re-entry (MAR-107 AC-5)")

    def test_adr_0042_d4_records_option_a_chosen(self):
        """AC-5: the D4 section must state Option A was chosen (formalize the
        shipped detection point unchanged)."""
        body = self._adr_body()
        d4_start = body.find("### D4")
        self.assertGreater(d4_start, -1, "### D4 heading must exist")
        d4_section = body[d4_start:]
        self.assertIsNotNone(
            re.search(r"(?i)option a.{0,300}(unchanged|formaliz)|"
                      r"(unchanged|formaliz).{0,300}option a",
                      d4_section, re.DOTALL),
            "docs/architecture/adr/0042 D4 section must record Option A chosen "
            "(formalize the shipped detection point unchanged) (MAR-107 AC-5)")


class TestReflectionMdCeilingContract(unittest.TestCase):
    """MAR-57 Spec 04's ceiling contract, as ADR-0095 re-founded it.

    What stood here pinned the in-loop ceiling RAISE: reflection.md had to
    describe an escalation recomputing the ceiling mid-run, the iteration-start
    detection point it happened at (MAR-107 D4), and the fold-boundary stage
    re-entry that came with crossing from a fast lane into a full one. All
    three describe motion that no longer happens.

    The invariants those paragraphs were careful not to weaken — the verifier
    is the in-loop gate everywhere, the TDD/coverage gate is never trimmed —
    are the part worth keeping, and they are pinned here unchanged. What is new
    is the reason they are now easy to hold: the ceiling is a property of the
    path, the path is judged once, and neither moves."""

    def _reflection_md_path(self):
        return os.path.join(REPO_ROOT, "docs", "requirements", "functional",
                            "reflection.md")

    def _body(self):
        return re.sub(r"\s+", " ", read(self._reflection_md_path()))

    def test_reflection_md_exists_at_expected_path(self):
        self.assertTrue(
            os.path.isfile(self._reflection_md_path()),
            "docs/requirements/functional/reflection.md must exist")

    def test_the_ceiling_belongs_to_the_workflow_not_the_path(self):
        """v0.5.0 finished the move the ADR started. The per-path ceilings
        were a property of the in-skill verify loop; that loop is now the
        WORKFLOW's (code -> review-code), so there is one cap and one place
        it is written. A doc restating a per-path number is restating a cap
        it does not own."""
        body = self._body()
        self.assertRegex(
            body, r"(?i)ceiling is \*\*not\*\* a property of the path",
            "reflection.md must say the ceiling is not a property of the path")
        self.assertRegex(
            body, r"(?i)loops\[\]\.max_iterations.{0,60}same on every path",
            "reflection.md must name ship.yaml's loop cap as the one ceiling")
        self.assertNotRegex(
            body, r"(?i)at most \*\*\d+ iterations\*\*",
            "reflection.md must not restate a per-path iteration ceiling")

    def test_reflection_md_invariants_preserved(self):
        """AC-7, unchanged in substance: the two absolute invariants survive
        the rewrite. Only the words that scoped them moved -- from "in every
        lane" to "on every delivery path", and from the in-skill verifier to
        /acs:review-code, which is the step that now runs on all of them."""
        body = self._body()
        self.assertIn(
            "Absolute invariants", body,
            "reflection.md must retain the 'Absolute invariants' block")
        self.assertRegex(
            body,
            r"(?i)review always runs.{0,60}every delivery path|"
            r"every delivery path.{0,80}review always runs",
            "reflection.md must retain the review-always-runs invariant")
        self.assertRegex(
            body,
            r"(?i)TDD.{0,120}coverage gate.{0,60}never trimmed|"
            r"coverage gate.{0,60}never trimmed",
            "reflection.md must retain the TDD/coverage-gate invariant")

    def test_the_retired_motion_is_not_still_described_as_live(self):
        body = self._body()
        for m in re.finditer(r"(?i)detection point|fold.boundary|"
                             r"VERIFY_ITERATION_CAP", body):
            window = body[max(0, m.start() - 400):m.end() + 400]
            self.assertRegex(
                window, r"(?i)MAR-57 made|retired|no longer|none of that|"
                        r"used to|went with|ADR-0095",
                "reflection.md describes retired escalation machinery as "
                "live: %r" % window[:200])


class TestClarifyBatchingContract(unittest.TestCase):
    """MAR-61 (spec 03): pin the grouped-ask clarify-batching contract across
    all 9 hooked coordinator skill bodies and the cross-cutting requirements.
    Additive existence/co-occurrence assertions only — they enforce AC-7
    so a future edit that drops the grouped-ask prose fails CI."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def test_grouped_ask_present_in_all_hooked_skills(self):
        for name in HOOKED_SKILLS:
            body = read_skill_contract(name)
            # Co-occurrence: "ONE grouped" near "interaction" (may span a line
            # break). re.DOTALL so "." crosses newlines — same discipline as
            # the MAR-47 co-occurrence tests (test_skill_contracts.py:289-292).
            self.assertIsNotNone(
                re.search(
                    r"(?i)(ONE grouped[\s\S]{0,50}interaction"
                    r"|grouped[\s\S]{0,50}interaction"
                    r"|single[\s\S]{0,80}interaction[\s\S]{0,80}question)",
                    body),
                "%s: SKILL.md must document presenting >=2 open clarifications in "
                "ONE grouped interaction (MAR-61 AC-7)" % name)

    def test_per_question_ledger_entry_documented_in_all_hooked_skills(self):
        for name in HOOKED_SKILLS:
            body = read_skill_contract(name)
            # Co-occurrence: "each answer" near "clarify.py" or "per question"
            # near "clarify.py", or "one C-<n>" phrasing.
            self.assertIsNotNone(
                re.search(
                    r"(?i)(each answer.*clarify\.py|per question.*clarify\.py"
                    r"|clarify\.py.*per question|one `C-"
                    r"|each.*own.*clarify\.py|clarify\.py add.*per question"
                    r"|Record each answer)",
                    body, re.DOTALL),
                "%s: SKILL.md must document recording each answer as its own "
                "clarify.py ledger entry (MAR-61 AC-7)" % name)

    def test_no_auto_answer_documented_in_all_hooked_skills(self):
        for name in HOOKED_SKILLS:
            body = read_skill_contract(name)
            # The prose must mention that questions are not skipped/merged/
            # auto-answered outside the assumption rule.
            self.assertIsNotNone(
                re.search(
                    r"(?i)(never skip|never.*merge|never.*auto.?answer"
                    r"|not.*skip.*question|outside.*assumption)",
                    body),
                "%s: SKILL.md must document not skipping/merging/auto-answering "
                "questions outside the assumption rule (MAR-61 AC-7)" % name)

    def test_skills_requirements_doc_carries_grouped_ask_rule(self):
        path = os.path.join(REPO_ROOT, "docs", "requirements", "functional", "skills.md")
        body = read(path)
        self.assertIsNotNone(
            re.search(
                r"(?i)(grouped interaction|ONE grouped|one.*interaction.*question"
                r"|grouped.*clarif)",
                body),
            "docs/requirements/functional/skills.md must document the grouped-ask rule "
            "(MAR-61 AC-7)")




class TestDocSyncAuthoringContract(unittest.TestCase):
    """MAR-65 Spec 01 (AC-1, AC-2, AC-4, AC-7): pin the doc-sync authoring contract
    that extends Execute step 4 to reconcile FACTUAL claims in prd.md/roadmap.md
    and flag (never rewrite) intent divergence. Additive assertions only —
    no existing assertion modified."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def agent_path(self, skill, role):
        return os.path.join(PLUGIN, "agents", "%s-%s.md" % (skill, role))

    def _code_body(self):
        return read_skill_contract("code")

    def _executor_body(self):
        return read(self.agent_path("code", "implementer"))

    def _planner_body(self):
        # The documentation map is the plan planner's charter item 4; the plan
        # phase moved to /acs:create-impl-plan.
        # the plan charter is the planner's survey
        return read(self.agent_path("create-impl-plan", "planner"))

    # --- AC-1: prd.md and roadmap.md named in SKILL.md step 4 ---

    def test_skill_step4_names_prd_md(self):
        """AC-1: code/SKILL.md must name prd.md within 2000 chars of the step-4 'part of
        the change' clause (the doc-update step heading). MAR-162 retitled
        the step-4 heading to 'Reconcile product-doc facts' — re-anchored
        from the retired 'Update the docs' heading."""
        body = self._code_body()
        anchor = body.find("**Reconcile product-doc facts")
        self.assertGreater(anchor, 0,
                           "code/SKILL.md must contain '**Reconcile product-doc facts' "
                           "step-4 heading")
        window = body[anchor:anchor + 2000]
        self.assertIn("prd.md", window,
                      "code/SKILL.md must name prd.md within 2000 chars of step-4 heading "
                      "(MAR-65 AC-1)")

    def test_skill_step4_names_roadmap_md(self):
        """AC-1: code/SKILL.md must name roadmap.md within 2000 chars of the step-4
        'Reconcile product-doc facts' heading (MAR-162 re-anchor)."""
        body = self._code_body()
        anchor = body.find("**Reconcile product-doc facts")
        self.assertGreater(anchor, 0,
                           "code/SKILL.md must contain '**Reconcile product-doc facts' "
                           "step-4 heading")
        window = body[anchor:anchor + 2000]
        self.assertIn("roadmap.md", window,
                      "code/SKILL.md must name roadmap.md within 2000 chars of step-4 heading "
                      "(MAR-65 AC-1)")

    def test_executor_step4_names_prd_md(self):
        """AC-1: code-executor.md must name prd.md in the step 4 block."""
        body = self._executor_body()
        self.assertIn("prd.md", body,
                      "code-executor.md must name prd.md in step 4 (MAR-65 AC-1)")

    def test_executor_step4_names_roadmap_md(self):
        """AC-1: code-executor.md must name roadmap.md in the step 4 block."""
        body = self._executor_body()
        self.assertIn("roadmap.md", body,
                      "code-executor.md must name roadmap.md in step 4 (MAR-65 AC-1)")

    def test_planner_docmap_names_prd_md(self):
        """AC-1: code-planner.md doc-map section must name prd.md."""
        body = self._planner_body()
        self.assertIn("prd.md", body,
                      "code-planner.md must name prd.md in the doc-map section (MAR-65 AC-1)")

    def test_planner_docmap_names_roadmap_md(self):
        """AC-1: code-planner.md doc-map section must name roadmap.md."""
        body = self._planner_body()
        self.assertIn("roadmap.md", body,
                      "code-planner.md must name roadmap.md in the doc-map section (MAR-65 AC-1)")

    # --- AC-2: intent-flag-never-rewrite rule ---

    def test_skill_flag_intent_co_occurrence(self):
        """AC-2: code/SKILL.md must have 'flag'/'FLAGS' co-occurring with 'intent'
        within 500 chars."""
        body = self._code_body()
        self.assertIsNotNone(
            re.search(r"(?i)(flag|FLAGS).{0,500}intent|intent.{0,500}(flag|FLAGS)", body, re.DOTALL),
            "code/SKILL.md must co-locate flag/FLAGS and intent within 500 chars (MAR-65 AC-2)")

    def test_skill_never_rewrite_intent(self):
        """AC-2: code/SKILL.md must carry 'never'/'NEVER' near 'rewrite' near 'intent'."""
        body = self._code_body()
        self.assertIsNotNone(
            re.search(r"(?i)(never|NEVER).{0,200}rewrite.{0,200}intent|"
                      r"intent.{0,200}(never|NEVER).{0,200}rewrite|"
                      r"(never|NEVER).{0,200}rewrite", body, re.DOTALL),
            "code/SKILL.md must carry never/NEVER near rewrite (MAR-65 AC-2)")

    def test_skill_intent_flag_names_result_document(self):
        """AC-2: code/SKILL.md must name 'result document' as the flag destination."""
        body = self._code_body()
        self.assertIsNotNone(
            re.search(r"(?i)result.{0,20}document", body),
            "code/SKILL.md must name 'result document' as intent-flag destination "
            "(MAR-65 AC-2)")

    def test_skill_intent_flag_names_pr_body(self):
        """AC-2: code/SKILL.md must name 'PR body' as the flag destination."""
        body = self._code_body()
        self.assertIsNotNone(
            re.search(r"(?i)PR.{0,10}body|pull.request.{0,10}body", body),
            "code/SKILL.md must name 'PR body' as intent-flag destination (MAR-65 AC-2)")

    def test_executor_never_rewrite_intent(self):
        """AC-2: code-executor.md must carry never/rewrite/intent co-occurrence."""
        body = self._executor_body()
        self.assertIsNotNone(
            re.search(r"(?i)(never|NEVER).{0,200}rewrite|rewrite.{0,200}(never|NEVER)",
                      body, re.DOTALL),
            "code-executor.md must carry never/NEVER near rewrite (MAR-65 AC-2)")

    # --- AC-4: factual/intent boundary with concrete examples ---

    def test_skill_factual_term_agent_counts(self):
        """AC-4: code/SKILL.md must name agent/subagent counts as a factual item."""
        body = self._code_body()
        self.assertIsNotNone(
            re.search(r"(?i)(agent.subagent.counts|agent counts|subagent counts)", body),
            "code/SKILL.md must name 'agent/subagent counts' as a factual item (MAR-65 AC-4)")

    def test_skill_factual_term_shipped_vs_planned(self):
        """AC-4: code/SKILL.md must name shipped-vs-planned status as a factual item."""
        body = self._code_body()
        self.assertIsNotNone(
            re.search(r"(?i)(shipped.vs.planned|shipped vs planned)", body),
            "code/SKILL.md must name 'shipped-vs-planned' as a factual item (MAR-65 AC-4)")

    def test_skill_factual_term_topology(self):
        """AC-4: code/SKILL.md must name topology as a factual item."""
        body = self._code_body()
        self.assertIn("topology", body,
                      "code/SKILL.md must name 'topology' as a factual item (MAR-65 AC-4)")

    def test_skill_factual_term_version(self):
        """AC-4: code/SKILL.md must name version numbers as a factual item."""
        body = self._code_body()
        self.assertIn("version", body,
                      "code/SKILL.md must name 'version' as a factual item (MAR-65 AC-4)")

    def test_skill_intent_term_goals(self):
        """AC-4: code/SKILL.md must name goals as an intent item."""
        body = self._code_body()
        self.assertIn("goals", body,
                      "code/SKILL.md must name 'goals' as an intent item (MAR-65 AC-4)")

    def test_skill_intent_term_nfr(self):
        """AC-4: code/SKILL.md must name NFR/non-functional as an intent item."""
        body = self._code_body()
        self.assertIsNotNone(
            re.search(r"(?i)(NFR|non-functional)", body),
            "code/SKILL.md must name 'NFR'/'non-functional' as an intent item (MAR-65 AC-4)")

    def test_skill_intent_term_scope(self):
        """AC-4: code/SKILL.md must name scope as an intent item."""
        body = self._code_body()
        self.assertIn("scope", body,
                      "code/SKILL.md must name 'scope' as an intent item (MAR-65 AC-4)")

    def test_skill_intent_term_vision(self):
        """AC-4: code/SKILL.md must name vision as an intent item."""
        body = self._code_body()
        self.assertIn("vision", body,
                      "code/SKILL.md must name 'vision' as an intent item (MAR-65 AC-4)")

    def test_executor_factual_term_agent_counts(self):
        """AC-4: code-executor.md must name agent/subagent counts as a factual item."""
        body = self._executor_body()
        self.assertIsNotNone(
            re.search(r"(?i)(agent.subagent.counts|agent counts|subagent counts)", body),
            "code-executor.md must name 'agent/subagent counts' as a factual item "
            "(MAR-65 AC-4)")

    def test_executor_factual_term_shipped_vs_planned(self):
        """AC-4: code-executor.md must name shipped-vs-planned status as a factual item."""
        body = self._executor_body()
        self.assertIsNotNone(
            re.search(r"(?i)(shipped.vs.planned|shipped vs planned)", body),
            "code-executor.md must name 'shipped-vs-planned' as a factual item (MAR-65 AC-4)")

    def test_executor_factual_term_topology(self):
        """AC-4: code-executor.md must name topology as a factual item."""
        body = self._executor_body()
        self.assertIn("topology", body,
                      "code-executor.md must name 'topology' as a factual item (MAR-65 AC-4)")

    def test_executor_intent_term_goals(self):
        """AC-4: code-executor.md must name goals as an intent item."""
        body = self._executor_body()
        self.assertIn("goals", body,
                      "code-executor.md must name 'goals' as an intent item (MAR-65 AC-4)")

    def test_executor_intent_term_nfr(self):
        """AC-4: code-executor.md must name NFR/non-functional as an intent item."""
        body = self._executor_body()
        self.assertIsNotNone(
            re.search(r"(?i)(NFR|non-functional)", body),
            "code-executor.md must name 'NFR'/'non-functional' as an intent item "
            "(MAR-65 AC-4)")

    def test_executor_intent_term_vision(self):
        """AC-4: code-executor.md must name vision as an intent item."""
        body = self._executor_body()
        self.assertIn("vision", body,
                      "code-executor.md must name 'vision' as an intent item (MAR-65 AC-4)")

    # --- AC-7: regression guard (the doc-set locations still reach docs-sync) ---
    #
    # ADR-0102: no setting locates a document. The guard is now that
    # /acs:docs-sync still locates each doc set and hands it to its doc-updater
    # under the constraint that names what it carries, and that neither side
    # still names the removed settings key.

    def _assert_names_location(self, body, where, constraint, removed_key):
        self.assertIn(constraint, body,
                      "%s must name the `%s` constraint (the located set that "
                      "replaced %s, ADR-0102)" % (where, constraint, removed_key))
        self.assertNotIn(removed_key, body,
                         "%s must not name the removed setting %s (ADR-0102)"
                         % (where, removed_key))

    def test_docs_sync_passes_requirements_dir(self):
        """The doc-set locations belong to /acs:docs-sync now. They passed
        through /acs:code while it authored docs per commit; it does not.
        docs-sync locates the requirements set and passes it as
        `requirements_dir`."""
        self._assert_names_location(read_skill_contract("docs-sync"),
                                    "docs-sync/SKILL.md", "requirements_dir",
                                    "requirements_path")

    def test_docs_sync_passes_architecture_dir(self):
        """docs-sync locates the architecture set and passes it as
        `architecture_dir`."""
        self._assert_names_location(read_skill_contract("docs-sync"),
                                    "docs-sync/SKILL.md", "architecture_dir",
                                    "architecture_path")

    def test_docs_sync_passes_adr_dir(self):
        """docs-sync locates the ADR folder and passes it as `adr_dir`."""
        self._assert_names_location(read_skill_contract("docs-sync"),
                                    "docs-sync/SKILL.md", "adr_dir", "adr_path")

    def test_doc_updater_reads_requirements_dir(self):
        """AC-7: MAR-162 (branch A) moved the doc-set locations from
        code-executor.md's per-commit doc mechanics to docs-sync's writer
        (docs-sync-doc-updater.md since the per-skill subagents) and its
        independently re-derived doc-delta production; ADR-0102 renamed them
        to the constraints that carry the located sets."""
        self._assert_names_location(read(self.agent_path("docs-sync", "doc-updater")),
                                    "docs-sync-doc-updater.md", "requirements_dir",
                                    "requirements_path")

    def test_doc_updater_reads_architecture_dir(self):
        """AC-7 (MAR-162, ADR-0102): see test_doc_updater_reads_requirements_dir."""
        self._assert_names_location(read(self.agent_path("docs-sync", "doc-updater")),
                                    "docs-sync-doc-updater.md", "architecture_dir",
                                    "architecture_path")

    def test_doc_updater_reads_adr_dir(self):
        """AC-7 (MAR-162, ADR-0102): see test_doc_updater_reads_requirements_dir."""
        self._assert_names_location(read(self.agent_path("docs-sync", "doc-updater")),
                                    "docs-sync-doc-updater.md", "adr_dir", "adr_path")


class TestAdr0007Amendment(unittest.TestCase):
    """MAR-65 Spec 03 (AC-5): pin the ADR-0007 amendment that extends the
    induction loop to factual prd/roadmap content. Additive assertions only."""

    def _adr_path(self):
        return os.path.join(REPO_ROOT, "docs", "architecture", "adr", "0007-living-docs-by-induction.md")

    def _adr_index_path(self):
        return os.path.join(REPO_ROOT, "docs", "architecture", "adr", "README.md")

    def _adr_body(self):
        return read(self._adr_path())

    def _index_body(self):
        return read(self._adr_index_path())

    # --- AC-5: ADR-0007 names factual prd/roadmap content ---

    def test_adr_names_prd_md(self):
        """AC-5: docs/architecture/adr/0007 must contain 'prd.md'."""
        body = self._adr_body()
        self.assertIn("prd.md", body,
                      "docs/architecture/adr/0007-living-docs-by-induction.md must contain 'prd.md' "
                      "(MAR-65 AC-5 — extended scope)")

    def test_adr_names_roadmap_md(self):
        """AC-5: docs/architecture/adr/0007 must contain 'roadmap.md'."""
        body = self._adr_body()
        self.assertIn("roadmap.md", body,
                      "docs/architecture/adr/0007-living-docs-by-induction.md must contain 'roadmap.md' "
                      "(MAR-65 AC-5 — extended scope)")

    def test_adr_factual_prd_co_occurrence(self):
        """AC-5: 'factual' must co-occur with 'prd' within 500 chars in ADR-0007."""
        body = self._adr_body()
        self.assertIsNotNone(
            re.search(r"(?i)factual.{0,500}prd|prd.{0,500}factual", body, re.DOTALL),
            "docs/architecture/adr/0007 must co-locate 'factual' and 'prd' within 500 chars "
            "(MAR-65 AC-5 — factual scope extension recorded)")

    def test_adr_intent_flag_co_occurrence(self):
        """AC-5: 'intent' must co-occur with 'flag'/'FLAGS' within 500 chars in ADR-0007."""
        body = self._adr_body()
        self.assertIsNotNone(
            re.search(r"(?i)intent.{0,500}(flag|FLAGS)|(flag|FLAGS).{0,500}intent",
                      body, re.DOTALL),
            "docs/architecture/adr/0007 must co-locate 'intent' and 'flag'/'FLAGS' within 500 chars "
            "(MAR-65 AC-5 — intent-flag rule recorded)")

    def test_adr_status_still_accepted(self):
        """AC-5: ADR-0007 status must remain 'Accepted'."""
        body = self._adr_body()
        self.assertIn("Accepted", body,
                      "docs/architecture/adr/0007 status must remain 'Accepted' (MAR-65 AC-5)")

    # --- AC-5: ADR index consistent ---

    def test_adr_index_has_0007_entry(self):
        """AC-5: docs/architecture/adr/README.md must contain '0007'."""
        body = self._index_body()
        self.assertIn("0007", body,
                      "docs/architecture/adr/README.md must contain '0007' entry (MAR-65 AC-5)")

    def test_adr_index_0007_mentions_product_or_prd(self):
        """AC-5: 'prd' or 'product' must appear within 200 chars of '0007' in
        docs/architecture/adr/README.md."""
        body = self._index_body()
        self.assertIsNotNone(
            re.search(r"(?i)0007.{0,200}(prd|product)|(prd|product).{0,200}0007",
                      body, re.DOTALL),
            "docs/architecture/adr/README.md must mention 'prd'/'product' within 200 chars of '0007' "
            "(MAR-65 AC-5 — index summary updated)")


class TestSimplicityScopeRestraintLayer(unittest.TestCase):
    """Pin the Simplicity First + Surgical Changes restraint layer across all
    three code agents, SKILL.md, the shared docs, and the CHANGELOG (MAR-2)."""

    def agent_path(self, skill, role):
        return os.path.join(PLUGIN, "agents", "%s-%s.md" % (skill, role))

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def _executor(self):
        return read(self.agent_path("code", "implementer"))

    def _planner(self):
        # The plan phase (and its planner) moved to /acs:create-impl-plan.
        # the plan charter is the planner's survey
        return read(self.agent_path("create-impl-plan", "planner"))

    def _verifier(self):
        """The restraint layer's REVIEW half moved with the review: lens E
        judges quality, standards, simplicity and scope creep (§3.6)."""
        return read(self.agent_path("review-code", "lens"))

    def _skill(self):
        return read(self.skill_path("code"))

    def _skills_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "skills.md"))

    def _reflection_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "reflection.md"))

    def _changelog(self):
        return read(os.path.join(PLUGIN, "CHANGELOG.md"))

    # --- AC-1: executor carries Simplicity First ---

    def test_executor_simplicity_first_present(self):
        """AC-1: code-executor.md must contain 'Simplicity First'."""
        self.assertIn("Simplicity First", self._executor(),
                      "code-executor.md must contain 'Simplicity First' (MAR-2 AC-1)")

    def test_executor_simplicity_first_200_50(self):
        """AC-1: '200' and '50' must co-occur within 200 chars (the 200->50 rewrite heuristic)."""
        body = self._executor()
        self.assertIsNotNone(
            re.search(r"200.{0,200}50|50.{0,200}200", body, re.DOTALL),
            "code-executor.md must co-locate '200' and '50' within 200 chars (MAR-2 AC-1)")

    def test_executor_simplicity_first_senior_check(self):
        """AC-1: 'senior' or 'overcomplicated' must appear within 300 chars of
        'Simplicity First' (the senior-engineer check)."""
        body = self._executor()
        self.assertIsNotNone(
            re.search(
                r"(?i)Simplicity First.{0,300}(senior|overcomplicated)|"
                r"(senior|overcomplicated).{0,300}Simplicity First",
                body, re.DOTALL),
            "code-executor.md must co-locate 'senior'/'overcomplicated' within 300 chars "
            "of 'Simplicity First' (MAR-2 AC-1)")

    # --- AC-2: executor carries Surgical Changes ---

    def test_executor_surgical_changes_present(self):
        """AC-2: code-executor.md must contain 'Surgical Changes'."""
        self.assertIn("Surgical Changes", self._executor(),
                      "code-executor.md must contain 'Surgical Changes' (MAR-2 AC-2)")

    def test_executor_surgical_traces_to_spec(self):
        """AC-2: 'traces' or 'trace' must appear within 300 chars of 'Surgical'."""
        body = self._executor()
        self.assertIsNotNone(
            re.search(r"(?i)Surgical.{0,300}trac(e|es)|trac(e|es).{0,300}Surgical",
                      body, re.DOTALL),
            "code-executor.md must co-locate 'trace'/'traces' within 300 chars "
            "of 'Surgical' (MAR-2 AC-2)")

    def test_executor_surgical_no_adjacent_refactor(self):
        """AC-2: 'refactor' or 'reformat' must appear within 500 chars of
        'Surgical Changes'."""
        body = self._executor()
        self.assertIsNotNone(
            re.search(
                r"(?i)Surgical Changes.{0,500}(refactor|reformat)|"
                r"(refactor|reformat).{0,500}Surgical Changes",
                body, re.DOTALL),
            "code-executor.md must co-locate 'refactor'/'reformat' within 500 chars "
            "of 'Surgical Changes' (MAR-2 AC-2)")

    def test_executor_surgical_own_orphan(self):
        """AC-2: 'orphan' must appear within 500 chars of 'Surgical Changes'."""
        body = self._executor()
        self.assertIsNotNone(
            re.search(r"(?i)Surgical Changes.{0,500}orphan|orphan.{0,500}Surgical Changes",
                      body, re.DOTALL),
            "code-executor.md must co-locate 'orphan' within 500 chars "
            "of 'Surgical Changes' (MAR-2 AC-2)")

    # --- AC-3: planner carries minimal-surface / no-speculative-scope ---

    def test_planner_minimal_surface_present(self):
        """AC-3: code-planner.md must co-locate 'minimal' with 'surface' or a
        change-surface pattern."""
        body = self._planner()
        self.assertIsNotNone(
            re.search(r"(?i)minimal.{0,80}(surface|change surface)|"
                      r"(surface|change surface).{0,80}minimal",
                      body, re.DOTALL),
            "code-planner.md must co-locate 'minimal' and 'surface'/'change surface' "
            "(MAR-2 AC-3)")

    def test_planner_no_speculative_scope(self):
        """AC-3: 'speculative' must appear within 400 chars of 'minimal' in
        code-planner.md."""
        body = self._planner()
        self.assertIsNotNone(
            re.search(r"(?i)minimal.{0,400}speculative|speculative.{0,400}minimal",
                      body, re.DOTALL),
            "code-planner.md must co-locate 'speculative' within 400 chars "
            "of 'minimal' (MAR-2 AC-3)")

    # --- AC-4: verifier carries Simplicity & scope dimension, blocking ---

    def test_verifier_simplicity_scope_dimension_present(self):
        """AC-4: 'Simplicity' and 'scope' must co-occur within 50 chars in
        code-verifier.md (the dimension name)."""
        body = self._verifier()
        self.assertIsNotNone(
            re.search(r"(?i)Simplicity.{0,50}scope|scope.{0,50}Simplicity",
                      body, re.DOTALL),
            "code-verifier.md must co-locate 'Simplicity' and 'scope' within 50 chars "
            "(MAR-2 AC-4 — dimension name)")

    def test_verifier_simplicity_scope_overcomplication(self):
        """AC-4: 'overcompl' must appear within 500 chars of 'Simplicity' in
        code-verifier.md."""
        body = self._verifier()
        self.assertIsNotNone(
            re.search(r"(?i)Simplicity.{0,500}overcompl|overcompl.{0,500}Simplicity",
                      body, re.DOTALL),
            "code-verifier.md must co-locate 'overcompl' within 500 chars "
            "of 'Simplicity' (MAR-2 AC-4)")

    def test_verifier_simplicity_scope_out_of_scope(self):
        """AC-4: 'out-of-scope' or 'out of scope' must appear within 500 chars
        of 'Simplicity' in code-verifier.md."""
        body = self._verifier()
        self.assertIsNotNone(
            re.search(r"(?i)Simplicity.{0,500}out.of.scope|out.of.scope.{0,500}Simplicity",
                      body, re.DOTALL),
            "code-verifier.md must co-locate 'out-of-scope'/'out of scope' within 500 chars "
            "of 'Simplicity' (MAR-2 AC-4)")

    def test_verifier_simplicity_scope_blocking(self):
        """AC-4: 'blocking' must appear within 500 chars of 'Simplicity' in
        code-verifier.md."""
        body = self._verifier()
        self.assertIsNotNone(
            re.search(r"(?i)Simplicity.{0,500}blocking|blocking.{0,500}Simplicity",
                      body, re.DOTALL),
            "code-verifier.md must co-locate 'blocking' within 500 chars "
            "of 'Simplicity' (MAR-2 AC-4)")

    # --- AC-5: shared docs carry restraint-layer token ---

    def test_skills_md_simplicity_scope_present(self):
        """AC-5: docs/requirements/functional/skills.md must co-locate 'Simplicity' and
        'scope' within 100 chars."""
        body = self._skills_req()
        self.assertIsNotNone(
            re.search(r"(?i)Simplicity.{0,100}scope|scope.{0,100}Simplicity",
                      body, re.DOTALL),
            "docs/requirements/functional/skills.md must co-locate 'Simplicity' and 'scope' "
            "within 100 chars (MAR-2 AC-5)")

    def test_reflection_md_simplicity_scope_present(self):
        """AC-5: docs/requirements/functional/reflection.md must co-locate 'Simplicity'
        and 'scope' within 100 chars."""
        body = self._reflection_req()
        self.assertIsNotNone(
            re.search(r"(?i)Simplicity.{0,100}scope|scope.{0,100}Simplicity",
                      body, re.DOTALL),
            "docs/requirements/functional/reflection.md must co-locate 'Simplicity' and 'scope' "
            "within 100 chars (MAR-2 AC-5)")

    # --- AC-6: cross-agent — all three agents carry both rule names ---

    def test_all_three_agents_carry_simplicity_first(self):
        """AC-6: code-implementer, review-code-lens and the plan planner (whose
        charter moved to create-impl-plan-planner.md) must each contain
        'Simplicity First'."""
        for agent in ("code-implementer", "review-code-lens",
                      "create-impl-plan-planner"):
            body = read(os.path.join(PLUGIN, "agents", "%s.md" % agent))
            self.assertIn("Simplicity First", body,
                          "%s.md must contain 'Simplicity First' (MAR-2 AC-6)" % agent)

    def test_all_three_agents_carry_surgical_changes(self):
        """AC-6: the same three agents must each contain 'Surgical Changes'."""
        for agent in ("code-implementer", "review-code-lens",
                      "create-impl-plan-planner"):
            body = read(os.path.join(PLUGIN, "agents", "%s.md" % agent))
            self.assertIn("Surgical Changes", body,
                          "%s.md must contain 'Surgical Changes' (MAR-2 AC-6)" % agent)

    # --- AC-7: MAR-2 has a CHANGELOG entry (in [Unreleased] before release,
    #     or a released [X.Y.Z] section once cut — anchored on the entry itself
    #     so a release that moves it out of [Unreleased] stays green) ---

    def test_changelog_unreleased_mar2_entry(self):
        """AC-7: a '(MAR-2)' entry must be documented in CHANGELOG.md."""
        body = self._changelog()
        self.assertIn(
            "(MAR-2)", body,
            "CHANGELOG.md must contain a '(MAR-2)' entry (MAR-2 AC-7)")

    def test_changelog_unreleased_restraint_layer_token(self):
        """AC-7: 'restraint' or 'Simplicity' must appear within 500 chars of the
        '(MAR-2)' CHANGELOG entry."""
        body = self._changelog()
        self.assertIsNotNone(
            re.search(
                r"(?i)\(MAR-2\).{0,500}(restraint|Simplicity)|"
                r"(restraint|Simplicity).{0,500}\(MAR-2\)",
                body, re.DOTALL),
            "CHANGELOG.md must contain 'restraint'/'Simplicity' within 500 chars "
            "of the '(MAR-2)' entry (MAR-2 AC-7)")


class TestSpecSimplicityGate(unittest.TestCase):
    """Pin the spec-time simplicity gate added to /acs:create-spec (MAR-88).

    create-spec is deleted by MAR-156 (Task 01); the planner-only surfacing
    behavior itself MIGRATES into code-planner.md's decompose step (MAR-156
    Task 02, clarifications C-5) rather than being retired -- see the
    migrated-gate pinned tests added there. This class keeps only the
    assertions that read files MAR-156 does not touch (the historical MAR-88
    footprint in docs/requirements/functional/skills.md and reflection.md,
    plus the CHANGELOG.md entry), which stay accurate as a record of MAR-88's
    original landing regardless of create-spec's later deletion."""

    def _skills_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "skills.md"))

    def _reflection_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "reflection.md"))

    def _changelog(self):
        return read(os.path.join(PLUGIN, "CHANGELOG.md"))

    # --- AC-4: requirements SoT coverage ---

    def test_skills_req_carries_gate(self):
        """AC-4: docs/requirements/functional/skills.md's /create-spec block must
        co-locate 'materially' and 'surface'."""
        body = self._skills_req()
        self.assertIsNotNone(
            re.search(r"(?i)materially.{0,400}surface|surface.{0,400}materially",
                      body, re.DOTALL),
            "docs/requirements/functional/skills.md must co-locate 'materially' and "
            "'surface' within 400 chars (MAR-88 AC-4)")

    def test_reflection_req_carries_deconfliction(self):
        """AC-4/AC-7: docs/requirements/functional/reflection.md must co-locate
        'surface' and 'decision' (the spec-time-vs-code-time deconfliction
        clause)."""
        body = self._reflection_req()
        self.assertIsNotNone(
            re.search(r"(?i)surface.{0,400}decision|decision.{0,400}surface",
                      body, re.DOTALL),
            "docs/requirements/functional/reflection.md must co-locate 'surface' and "
            "'decision' within 400 chars (MAR-88 AC-4/AC-7)")

    # --- AC-5: CHANGELOG entry ---

    def test_changelog_unreleased_mar88_entry(self):
        """AC-5: '(MAR-88)' must appear somewhere in CHANGELOG.md at/after
        '[Unreleased]' — uses the same section-slice technique as
        test_changelog_unreleased_mar101_entry rather than a fixed-width
        DOTALL bleed-through window: a raw '.{0,500}' budget is consumed by
        whatever [Unreleased] entries accumulate ahead of (MAR-88) as later
        tickets land (MAR-103 pushed the distance past 500 chars; not a
        weakening of intent, only of the fragile distance mechanism, same
        discovery as MAR-102's CHANGELOG test fix)."""
        body = self._changelog()
        unreleased_idx = body.find("[Unreleased]")
        self.assertNotEqual(unreleased_idx, -1, "CHANGELOG.md must carry an [Unreleased] heading")
        self.assertIn("(MAR-88)", body[unreleased_idx:],
                      "CHANGELOG.md must contain '(MAR-88)' at or after "
                      "'[Unreleased]' (MAR-88 AC-5)")


class TestReconcileTicketIssueLinkage(unittest.TestCase):
    """MAR-75 spec 02: pin the reconciliation prose contract (acs ticket id <->
    GitHub issue/PR) that spec 01 introduces across create-ticket, create-pr,
    merge-pr, and setup, plus the three description templates and pr-default.md.
    Written TDD-first (RED before spec 01's SKILL.md/template edits land);
    turns GREEN once spec 01 is implemented. Additive only — no existing
    assertion in this file is modified."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def template_path(self, name):
        return os.path.join(PLUGIN, "templates", "%s.md" % name)

    def test_create_ticket_step5_embeds_acs_id_on_issue(self):
        """AC-1, AC-6 (prose proof): create-ticket/SKILL.md Step 5's github
        branch carries the acs-ticket-id-on-issue-body instruction co-occurring
        with `gh issue create`, and the three type description templates each
        contain the acs-id line rendered identically (`acs-ticket: {ticket_id}`)."""
        # Step 5 moved into `references/tracker-sync.md` -- it only runs when
        # the tracker provider is github or jira -- so read the contract.
        body = read_skill_contract("create-ticket")
        self.assertIsNotNone(
            re.search(r"(?s)issue[- ]create.{0,1200}acs-ticket:|acs-ticket:.{0,1200}issue[- ]create", body),
            "create-ticket/SKILL.md Step 5 must co-locate 'acs-ticket:' with "
            "the issue create within a bounded window (MAR-75 AC-1)")
        for name in ("task-default", "story-default", "epic-default"):
            tmpl = read(self.template_path(name))
            self.assertIn("acs-ticket: {ticket_id}", tmpl,
                          "%s must carry the byte-identical 'acs-ticket: {ticket_id}' "
                          "line (MAR-75 AC-1, AC-6, R-3)" % name)

    def test_create_ticket_step5_fills_labels_assignee_milestone_fields(self):
        """AC-6 (prose proof): Step 5's github branch enumerates label
        (ACS + type, create-if-absent), assignee-when-known, milestone-when-
        defined, and Project field-fill, plus surfacing a schema-undefined
        field rather than silently skipping it."""
        body = read_skill_contract("create-ticket")
        # MAR-525: the enumeration moved into `acs.py tracker sync`, so AC-6 is
        # read from the calls it makes; the skill states the same coverage.
        calls = " | ".join(_sync_calls())
        self.assertIn(_R + "/labels -X POST -f name=ACS", calls)
        self.assertIn(_R + "/labels -X POST -f name=task", calls)
        self.assertIn("/issues/9/labels -X POST -f labels[]=ACS -f labels[]=task", calls)
        self.assertIn("/issues/9/assignees -X POST -f assignees[]=dana", calls)
        self.assertIn("/issues/9 -X PATCH -F milestone=1", calls)  # the v1 milestone
        for word in ("labels", "assignee", "milestone", "Project"):
            self.assertIn(word, body)
        self.assertIsNotNone(
            re.search(r"(?i)(surfaced|surfac\w*).{0,200}(not silently|never silently)|"
                      r"(not silently|never silently).{0,200}(surfaced|surfac\w*)", body),
            "create-ticket/SKILL.md must state a schema-undefined Project field is "
            "surfaced, not silently skipped (MAR-75 AC-6)")

    def test_create_pr_body_carries_closes_reference(self):
        """AC-2, AC-7 (prose proof): create-pr/SKILL.md Step 2 references a
        GitHub-native `Closes #` linking instruction co-occurring with
        pr-default.md/the Ticket section, conditional on a synced github
        ticket; pr-default.md itself carries the new conditional bullet."""
        body = read(self.skill_path("create-pr"))
        self.assertIsNotNone(
            re.search(r"(?s)Closes #.{0,400}(pr-default|Ticket)|(pr-default|Ticket).{0,400}Closes #", body),
            "create-pr/SKILL.md Step 2 must co-locate 'Closes #' with "
            "'pr-default'/'Ticket' within a bounded window (MAR-75 AC-2, AC-7)")
        self.assertIsNotNone(
            re.search(r"(?i)provider.{0,60}github|github.{0,60}provider", body),
            "create-pr/SKILL.md must state the Closes # link is conditional on "
            "provider == github (MAR-75 AC-4)")
        pr_default = read(self.template_path("pr-default"))
        self.assertIn("Closes #{external_key}", pr_default,
                      "pr-default.md must carry the new conditional "
                      "'Closes #{external_key}' bullet (MAR-75 AC-2, R-2)")

    def test_merge_pr_close_comment_carries_acs_id_and_pr_ref(self):
        """AC-3, AC-5 (prose proof): merge-pr/SKILL.md Step 2's gh issue close
        comment instruction co-occurs with both an acs-ticket-id token and a
        PR back-reference within a bounded window."""
        body = read(self.skill_path("merge-pr"))
        self.assertIsNotNone(
            re.search(
                r"(?s)issues/<external\.key>/comments.{0,300}\{ticket_id\}.{0,300}(PR #|\{pr\.url\}|\{pr\.number\})|"
                r"issues/<external\.key>/comments.{0,300}(PR #|\{pr\.url\}|\{pr\.number\}).{0,300}\{ticket_id\}",
                body),
            "merge-pr/SKILL.md Step 2 gh issue close comment must co-occur with "
            "both {ticket_id} and a PR back-reference (MAR-75 AC-3, AC-5)")

    def test_unsynced_nonregression_clause_present(self):
        """AC-4 (prose proof): create-ticket/SKILL.md and create-pr/SKILL.md
        each state the local/unsynced non-regression clause — no Closes #
        line is emitted when the ticket is unsynced."""
        create_ticket_body = read_skill_contract("create-ticket")
        create_pr_body = read_skill_contract("create-pr")
        self.assertIsNotNone(
            re.search(r"(?i)local.{0,200}(unsynced|skip)|unsynced.{0,200}local", create_ticket_body),
            "create-ticket/SKILL.md must state the local/unsynced non-regression "
            "clause (MAR-75 AC-4)")
        self.assertIsNotNone(
            re.search(r"(?i)(local|unsynced).{0,300}(omit|bullet is omitted)|"
                      r"(omit|bullet is omitted).{0,300}(local|unsynced)", create_pr_body),
            "create-pr/SKILL.md must state the local/unsynced non-regression "
            "clause — the Closes # bullet is omitted for unsynced tickets "
            "(MAR-75 AC-4)")



class TestCreateTicketSyncFixtureIsAValidTicket(unittest.TestCase):
    """The premise `_sync_calls` rests on.

    Its `--milestone v1` assertion proved only that the code echoes whatever
    the fixture set, because `milestone` was a key no schema declared: the
    assertion passed just as well when the milestone branch could never fire
    for a real ticket. Pinning the fixture to the schema is what makes the
    echo evidence -- if `milestone` is dropped from `ticket.schema.json`, this
    fails here rather than leaving a green assertion about a dead arm."""

    def _schema(self, name):
        with open(os.path.join(PLUGIN, "schemas", name), encoding="utf-8") as fh:
            return json.load(fh)

    def test_every_key_the_sync_fixture_sets_is_declared_by_the_ticket_schema(self):
        declared = self._schema("ticket.schema.json")["properties"]
        undeclared = sorted(k for k in _SYNC_TICKET if k not in declared)
        self.assertEqual(undeclared, [],
                         "the sync fixture must be a ticket, not a wish list")

    def test_the_milestone_the_sync_reads_comes_from_the_ticket_alone(self):
        self.assertIn("milestone", self._schema("ticket.schema.json")["properties"])
        tracker = self._schema("settings.schema.json")["properties"]["tracker"]
        self.assertNotIn("milestone", tracker["properties"],
                         "a ticket carries its own milestone; there is no settings-level default")


class TestCreatePrTrackerMetadataFill(unittest.TestCase):
    """MAR-101/MAR-103's acceptance criteria, re-pointed at the implementation.

    These pinned the tracker-metadata fill as PROSE in create-pr/SKILL.md and
    create-pr-executor.md (now `references/publish.md`, which the coordinator
    follows inline), because prose was where the mechanism lived. MAR-525
    moved it into `acs_lib.forge` and shrank the prose to one command, so the
    same criteria are now asserted where the behaviour is: a prose assertion
    against a skill that no longer carries the recipe would either fail or, kept
    alive by loosening it, assert nothing.

    Every AC below is the original one. What changed is only where it is read."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def reference_path(self, skill, name):
        return os.path.join(PLUGIN, "skills", skill, "references", name)

    def fill(self, responses, ticket=None, author="@me-login", resolver=None):
        gh = lib.Gh(responses=responses)
        out = lib.pr_metadata_fill(
            gh, {"tracker": {"github": {"owner": "acme", "project_number": 7}}},
            ticket or {"id": "SHOP-1", "type": "task"},
            {"number": 42, "url": "https://example.invalid/pull/42"},
            "/repo", author=author,
            resolver=resolver or (lambda root, files: {"owners": [], "reason": "no_codeowners_file"}))
        return gh, out

    def test_create_pr_fills_assignee_type_label_project_status(self):
        """AC-1/AC-2/AC-3: the fill assigns the PR, applies a type label
        distinct from the existing ACS label, and adds the item to the Project
        with a Status set."""
        gh, _out = self.fill(_PROJECT_RESPONSES)
        calls = " | ".join(gh.calls)
        self.assertIn(_R + "/issues/42/assignees -X POST -f assignees[]=me-login", calls)
        self.assertIn(_R + "/issues/42/labels -X POST -f labels[]=task", calls)
        self.assertIn("gh project item-add 7 --owner acme", calls)
        self.assertIn("--single-select-option-id opt-in-review", calls)

    def test_create_pr_project_schema_undefined_field_is_info_finding(self):
        """AC-3: a Project-schema-undefined field is surfaced, not silently
        skipped."""
        responses = dict(_PROJECT_RESPONSES)
        responses["gh project field-list"] = (0, json.dumps(
            {"fields": [{"id": "f-status", "name": "Status", "dataType": "SINGLE_SELECT",
                         "options": [{"id": "opt-in-review", "name": "In Review"}]}]}), "")
        _gh, out = self.fill(responses, ticket={"id": "SHOP-1", "type": "task",
                                                "priority": "high"})
        messages = [f["message"] for f in out["findings"]]
        self.assertTrue(any("defines no priority field" in m for m in messages), messages)
        self.assertTrue(all(f["severity"] == "info" for f in out["findings"]))

    def test_create_pr_metadata_fill_both_create_and_edit_paths(self):
        """AC-1: the fill runs after the PR number is known, so it is one call
        that both the create and the edit path reach -- the skill says so, and
        it takes --pr rather than branching on how the PR came to exist."""
        body = " ".join(read(self.skill_path("create-pr")).split())
        self.assertLess(body.find("**Record**"), body.find("pr metadata fill"))
        self.assertIn("Once the PR number is known", body)
        self.assertNotIn("create-only", body)

    def test_create_pr_metadata_local_unsynced_noop(self):
        """AC-4: local/unsynced is a no-op, stated in the block itself and
        enforced by the command."""
        body = " ".join(read(self.skill_path("create-pr")).split())
        window = body[body.find("pr metadata fill"):body.find("**Tracker sync.**")]
        self.assertRegex(window, r"(?i)(skipped|byte-identical)")

    def test_create_pr_metadata_failure_surfaced_not_aborting(self):
        """AC-5: a failed gh metadata call is a finding carrying the command,
        and the flow continues to the next sub-step."""
        responses = dict(_PROJECT_RESPONSES)
        responses[_R + "/issues/42/assignees"] = (1, "", "denied")
        gh, out = self.fill(responses)
        failure = [f for f in out["findings"] if f.get("error") == "denied"]
        self.assertEqual(len(failure), 1)
        self.assertEqual(failure[0]["severity"], "info")
        self.assertTrue(failure[0]["replayable"])
        self.assertIn("/assignees", failure[0]["command"])
        self.assertIn(_R + "/issues/42/labels -X POST -f labels[]=task", " | ".join(gh.calls),
                      "a failed sub-step must not abort the ones after it")

    def test_create_pr_deviates_from_item_add_format_json(self):
        """The named deviation: item-add carries no --format json on the PR
        path, and the id is resolved by listing with --limit 500."""
        gh, _out = self.fill(_PROJECT_RESPONSES)
        add = [c for c in gh.calls if c.startswith("gh project item-add")]
        self.assertEqual(len(add), 1)
        self.assertNotIn("--format json", add[0])
        self.assertIn("gh project item-list 7 --owner acme --format json --limit 500", gh.calls)

    def test_create_ticket_path_keeps_the_format_json_pairing(self):
        """The deviation is PR-path-only: create-ticket's item-add keeps the
        --format json it always paired with, so the two paths stay distinct on
        purpose rather than by accident."""
        gh = lib.Gh(responses=_PROJECT_RESPONSES)
        lib.project_fill(gh, {"tracker": {"github": {"owner": "acme", "project_number": 7}}},
                         {"id": "SHOP-1", "type": "task"}, "https://example.invalid/issues/9",
                         lib.TICKET_STATUS_OPTIONS, "project", [], item_add_json=True)
        add = [c for c in gh.calls if c.startswith("gh project item-add")]
        self.assertIn("--format json", add[0])

    def test_create_pr_publish_reference_has_metadata_fill_step(self):
        """Publish-reference coverage: the charter the coordinator follows
        inline still carries the step, now as the command plus what it does --
        it must not omit the step entirely."""
        body = read(self.reference_path("create-pr", "publish.md"))
        self.assertIn("pr metadata fill", body)
        for phrase in ("assigns the PR", "ticket-type label", "Project"):
            self.assertIn(phrase, body)

    def test_create_pr_calls_codeowners_resolve_in_step_6a(self):
        """MAR-103 AC-2: the reviewer set comes from codeowners resolution over
        the PR's own changed files."""
        seen = {}

        def resolver(root, files):
            seen["root"], seen["files"] = root, files
            return {"owners": ["@alice"], "reason": None}

        gh, _out = self.fill(_PROJECT_RESPONSES, resolver=resolver)
        self.assertIn(_R + "/pulls/42/files?per_page=100 --paginate --jq .[].filename", gh.calls)
        self.assertEqual(seen["files"], ["src/a.py", "docs/b.md"])
        self.assertEqual(seen["root"], "/repo")

    def test_create_pr_add_reviewer_drops_author(self):
        """MAR-103 AC-3: the author is never requested as a reviewer, and team
        owners go through the same call."""
        gh, out = self.fill(
            _PROJECT_RESPONSES,
            resolver=lambda root, files: {"owners": ["@me-login", "@alice", "@org/team"],
                                          "reason": None})
        self.assertIn(_R + "/pulls/42/requested_reviewers -X POST -f reviewers[]=alice "
                      "-f team_reviewers[]=team", gh.calls)
        self.assertIn("reviewers:@alice,@org/team", out["applied"])

    def test_create_pr_reviewer_graceful_skip_info_finding(self):
        """MAR-103 AC-4: an empty set is never an empty --add-reviewer call --
        it is one info finding naming WHICH of the three reasons applies."""
        cases = (
            ({"owners": [], "reason": "no_codeowners_file"}, "No CODEOWNERS file found"),
            ({"owners": [], "reason": "no_pattern_matched"},
             "No CODEOWNERS pattern matched the changed files"),
            ({"owners": ["@me-login"], "reason": None},
             "Only eligible reviewer is the PR author; skipped (self-review impossible)"),
        )
        for resolved, message in cases:
            with self.subTest(reason=resolved.get("reason")):
                gh, out = self.fill(_PROJECT_RESPONSES,
                                    resolver=lambda root, files, r=resolved: r)
                self.assertFalse([c for c in gh.calls if "--add-reviewer" in c])
                self.assertIn(message, [f["message"] for f in out["findings"]])

    def test_create_pr_groupb_fields_in_project_field_fill_window(self):
        """MAR-103 AC-5: Priority, Story Points and Parent are filled from the
        SAME field-list call, by the board's own names and dataTypes."""
        gh, out = self.fill(_PROJECT_RESPONSES, ticket={
            "id": "SHOP-1", "type": "task", "priority": "high", "story_points": 3,
            "external_parent": {"key": "#42"}})
        self.assertEqual(len([c for c in gh.calls if c.startswith("gh project field-list")]), 1,
                         "the Group-B fill must reuse Status's field-list call")
        calls = " | ".join(gh.calls)
        self.assertIn("--field-id f-priority --single-select-option-id opt-high", calls)
        self.assertIn("--field-id f-points --number 3", calls)
        self.assertIn("--field-id f-parent --text #42", calls)
        self.assertEqual([f for f in out["findings"] if f["severity"] != "info"], [])

    def test_create_pr_groupb_wrong_datatype_is_a_finding_never_a_write(self):
        """AC-5: a board field whose dataType the value cannot be written to
        gets a finding, never a wrong-type write attempt."""
        responses = dict(_PROJECT_RESPONSES)
        responses["gh project field-list"] = (0, json.dumps({"fields": [
            {"id": "f-status", "name": "Status", "dataType": "SINGLE_SELECT",
             "options": [{"id": "opt-in-review", "name": "In Review"}]},
            {"id": "f-priority", "name": "Priority", "dataType": "DATE"}]}), "")
        gh, out = self.fill(responses, ticket={"id": "SHOP-1", "type": "task",
                                               "priority": "high"})
        self.assertFalse([c for c in gh.calls if "f-priority" in c])
        self.assertTrue(any("cannot be written to" in f["message"] for f in out["findings"]))

    def test_create_pr_publish_reference_mirrors_reviewer_and_groupb(self):
        """The publish reference names the same command and the same
        non-critical contract, so the two cannot drift into different flows."""
        body = read(self.reference_path("create-pr", "publish.md"))
        self.assertIn("pr metadata fill", body)
        self.assertIn("CODEOWNERS", body)
        self.assertRegex(body, r"(?i)non-critical")


class TestCreateTicketGroupBFields(unittest.TestCase):
    """MAR-103 spec 03's acceptance criteria, re-pointed at the implementation.

    These pinned create-ticket's Group-B (Priority, Story Points, Parent)
    Project-field fill as PROSE. MAR-525 moved it into `acs_lib.forge`, shared
    with the create-pr path, so the criteria are asserted where the behaviour
    is. Every AC below is the original one."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def reference_path(self, skill, name):
        return os.path.join(PLUGIN, "skills", skill, "references", name)

    def sync(self, ticket, responses=None):
        merged = dict(_PROJECT_RESPONSES)
        merged.update(_ISSUE_RESPONSES)
        merged.update(responses or {})
        gh = lib.Gh(responses=merged)
        external, findings = lib.tracker_sync_one(
            gh, {"tracker": {"github": {"owner": "acme", "project_number": 7}}},
            ticket, tracker_body(self))
        return gh, external, findings

    def test_create_ticket_groupb_fields_are_filled_from_the_boards_own_names(self):
        """MAR-103 AC-3: Priority / Story Points / Parent are resolved against
        the board's field list, by the same table the create-pr path uses."""
        self.assertEqual(dict(lib.GROUP_B_FIELDS), {
            "priority": ("Priority",),
            "story_points": ("Story Points", "Points", "Estimate"),
            "parent": ("Parent", "Epic")})
        gh, external, findings = self.sync({
            "id": "SHOP-1", "type": "task", "priority": "high", "story_points": 3,
            "external_parent": {"key": "#42"}})
        self.assertEqual(external["key"], "9")
        calls = " | ".join(gh.calls)
        self.assertIn("--field-id f-priority --single-select-option-id opt-high", calls)
        self.assertIn("--field-id f-points --number 3", calls)
        self.assertIn("--field-id f-parent --text #42", calls)
        self.assertEqual(findings, [])

    def test_create_ticket_groupb_undefined_board_field_is_an_info_finding(self):
        """MAR-103 AC-3: a board naming none of a field's accepted spellings is
        surfaced, never silently skipped."""
        responses = {"gh project field-list": (0, json.dumps({"fields": [
            {"id": "f-status", "name": "Status", "dataType": "SINGLE_SELECT",
             "options": [{"id": "opt-p", "name": "In Progress"}]}]}), "")}
        _gh, _external, findings = self.sync(
            {"id": "SHOP-1", "type": "task", "story_points": 5}, responses)
        messages = [f["message"] for f in findings]
        self.assertTrue(any("defines no story points field" in m for m in messages), messages)
        self.assertTrue(any("Story Points, Points, Estimate" in m for m in messages), messages)

    def test_create_ticket_groupb_null_value_silent_skip(self):
        """MAR-103 AC-3 / C-4: a null Group-B value is skipped SILENTLY —
        expected data, not missing data — even when the board defines the
        field, mirroring the null-assignee rule."""
        gh, _external, findings = self.sync(
            {"id": "SHOP-1", "type": "task", "priority": "high",
             "story_points": None, "parent": None})
        self.assertFalse([c for c in gh.calls if "f-points" in c or "f-parent" in c])
        self.assertEqual([f for f in findings if "story points" in f["message"].lower()], [])
        self.assertEqual([f for f in findings if "parent" in f["message"].lower()], [])
        self.assertIn("--field-id f-priority", " | ".join(gh.calls))

    def test_create_ticket_materialize_reference_mirrors_groupb(self):
        """Materialize-reference coverage: the charter the coordinator follows
        inline names the same command, the same three fields, and the same
        null-value silent-skip rule."""
        body = read(self.reference_path("create-ticket", "materialize.md"))
        self.assertIn("tracker sync", body)
        for name in ("Priority", "Story Points", "Parent"):
            self.assertIn(name, body)
        self.assertIsNotNone(
            re.search(r"(?is)null.{0,200}(expected data|skip)|"
                      r"(expected data|skip).{0,200}null", body))


class TestCreatePrMetadataFillDocs(unittest.TestCase):
    """MAR-101 spec 02: pin the CHANGELOG + living-requirements documentation
    of spec 01's tracker-metadata-fill behavior. Additive only, strictly on
    CHANGELOG.md/skills.md prose — no assertion here touches create-pr's
    SKILL.md apply-flow body (that surface belongs to
    TestCreatePrTrackerMetadataFill / spec 01)."""

    def _changelog(self):
        return read(os.path.join(PLUGIN, "CHANGELOG.md"))

    def _skills_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "skills.md"))

    def test_changelog_unreleased_mar101_entry(self):
        """AC-7: '(MAR-101)' and '(MAR-88)' must each be locatable relative
        to '[Unreleased]' in CHANGELOG.md. Uses the same section-slice
        technique as test_changelog_unreleased_mar102_entry (see
        TestCreatePrInReviewStatusDocs) rather than a fixed-width DOTALL
        bleed-through window: a raw '.{0,500}' budget is consumed almost
        entirely by CHANGELOG.md's frozen [0.3.5] preamble and cannot
        tolerate any real [Unreleased] entry (discovered MAR-102; not a
        weakening of intent, only of the fragile distance mechanism)."""
        body = self._changelog()
        unreleased_idx = body.find("## [Unreleased]")
        self.assertNotEqual(unreleased_idx, -1, "CHANGELOG.md must carry an [Unreleased] heading")
        search_from = unreleased_idx + len("## [Unreleased]")
        next_heading = re.search(r"\n## \[[^\]]*\]", body[search_from:])
        self.assertIsNotNone(next_heading, "CHANGELOG.md must still have a dated section after [Unreleased]")
        unreleased_section_end = search_from + next_heading.start()
        # (MAR-101) was swept into [0.3.5] by the v0.3.5 release cut, so it is
        # searched for across the whole remainder of the document, not just
        # inside [Unreleased] — the pre-existing intent (the entry must still
        # exist somewhere in the CHANGELOG) is preserved.
        self.assertIn("(MAR-101)", body[unreleased_idx:],
                      "CHANGELOG.md must contain '(MAR-101)' (MAR-101 AC-7)")
        self.assertIn("(MAR-88)", body[unreleased_idx:],
                      "CHANGELOG.md must still contain '(MAR-88)' "
                      "(regression guard, MAR-88 AC-5)")
        self.assertNotIn("(MAR-101)", body[unreleased_idx:unreleased_section_end],
                          "sanity: (MAR-101) belongs to the dated [0.3.5] "
                          "section, not [Unreleased], post release-cut")

    def test_changelog_no_new_version_section(self):
        """AC-7: the section following [Unreleased] is a well-formed dated
        semver release heading — feature tickets never insert one (only a
        release cut may), and a malformed or undated heading is a defect."""
        body = self._changelog()
        unreleased_idx = body.find("## [Unreleased]")
        search_from = unreleased_idx + len("## [Unreleased]")
        next_heading = re.search(r"\n## \[[^\]]*\]", body[search_from:])
        self.assertIsNotNone(next_heading, "CHANGELOG.md must still have a dated section after [Unreleased]")
        next_heading_text = next_heading.group(0)
        self.assertRegex(next_heading_text, r"\n## \[\d+\.\d+\.\d+\]",
                         "the heading after [Unreleased] must be a dated semver "
                         "release section (MAR-101 AC-7: feature changesets never "
                         "insert version headings; release cuts do)")

    def test_skills_md_create_pr_section_has_mar101_standing_behavior(self):
        """AC-7: docs/requirements/functional/skills.md's '## 5. `/create-pr`' section
        carries a '(standing behavior, MAR-101)' bullet referencing
        assignee/type label/Project/Status. MAR-103 retires the
        '[ASSUMPTION] ... reviewers are left to repo conventions' clause
        (it is no longer true) and replaces it with a Group-A
        CODEOWNERS-derived standing-behavior bullet — this assertion is
        REWRITTEN (not deleted) to assert the retired state, per MAR-103
        Spec 04's required regression-assertion update."""
        body = self._skills_req()
        section_start = body.index("## 5. `/create-pr`")
        section_end = body.index("## 6. `/merge-pr`")
        section = body[section_start:section_end]
        self.assertIn("(standing behavior, MAR-101)", section,
                      "docs/requirements/functional/skills.md '/create-pr' section must carry "
                      "a '(standing behavior, MAR-101)' bullet (MAR-101 AC-7)")
        self.assertIsNotNone(
            re.search(r"(?is)assignee.{0,300}(type label|Project|Status)|"
                      r"(type label|Project|Status).{0,300}assignee", section),
            "the MAR-101 standing-behavior bullet must reference assignee "
            "co-occurring with type label/Project/Status (MAR-101 AC-7)")
        self.assertIsNone(
            re.search(r"(?s)reviewers\s+are left to repo conventions\.", section),
            "the retired reviewers-left-to-repo-conventions ASSUMPTION "
            "clause must be GONE from the '/create-pr' section (MAR-103 AC-6)")
        self.assertIsNotNone(
            re.search(r"(?is)CODEOWNERS.{0,300}(last-match-wins|author)|"
                      r"(last-match-wins|author).{0,300}CODEOWNERS", section),
            "the '/create-pr' section must carry the new Group-A "
            "CODEOWNERS-derived reviewers standing-behavior bullet "
            "(MAR-103 AC-2/AC-6)")


class TestFanoutTrackerSyncLoop(unittest.TestCase):
    """MAR-84 spec 01: pin the fan-out tracker-sync loop prose contract across
    create-ticket/SKILL.md and create-ticket-executor.md (now
    `references/materialize.md`, which the coordinator follows inline).
    Written TDD-first (RED before the Step 5 loop/record-external.py edits
    land); turns GREEN once spec 01 is implemented. Additive only — no
    existing assertion in this file (incl. TestReconcileTicketIssueLinkage's
    MAR-75 tests) is modified, per AC-5's regression gate."""

    def skill_path(self, name):
        return os.path.join(PLUGIN, "skills", name, "SKILL.md")

    def reference_path(self, skill, name):
        return os.path.join(PLUGIN, "skills", skill, "references", name)

    def _bodies(self):
        return {
            # The tracker-sync step this class pins now lives in
            # `references/tracker-sync.md`; reading SKILL.md plus that file
            # (and NOT materialize.md, the second body below) keeps each body
            # independently answerable, so a one-sided edit still fails.
            "create-ticket/SKILL.md": "\n".join(
                (read(self.skill_path("create-ticket")),
                 read(self.reference_path("create-ticket", "tracker-sync.md")))),
            "create-ticket/references/materialize.md": read(
                self.reference_path("create-ticket", "materialize.md")),
        }

    def test_loop_token_co_occurs_with_the_sync_command(self):
        """AC-2/AC-6: both files contain a per-ticket iteration token
        ('tickets to sync' / 'for each ticket to sync') co-occurring, within a
        bounded window, with the sync call — proving the loop actually wraps
        the sync rather than sitting disconnected from it.

        MAR-525 replaced the inline `gh issue create` recipe with `acs.py
        tracker sync`, which takes the whole set in one call; the token the AC
        looks for is that command."""
        for name, body in self._bodies().items():
            self.assertIsNotNone(
                re.search(r"(?is)(tickets to sync|for each ticket to sync)"
                          r".{0,1500}tracker sync|"
                          r"tracker sync.{0,1500}(tickets to sync|for each ticket to sync)",
                          body),
                "%s must co-locate a per-ticket iteration token with the "
                "tracker-sync call within a bounded window (MAR-84 AC-2/AC-6)" % name)

    def test_the_batch_really_iterates_the_set(self):
        """The same AC, one layer down: the command creates one issue per
        ticket, in the order it was given."""
        responses = dict(_PROJECT_RESPONSES)
        responses.update(_ISSUE_RESPONSES)
        gh = lib.Gh(responses=responses)
        body = tracker_body(self)
        out = lib.tracker_sync(
            gh, {}, [{"id": "SHOP-1", "type": "task"}, {"id": "SHOP-2", "type": "story"}],
            {"SHOP-1": body, "SHOP-2": body})
        self.assertEqual(len([c for c in gh.calls if c.startswith(_ISSUE_CREATE)]), 2)
        self.assertEqual(sorted(out["synced"]), ["SHOP-1", "SHOP-2"])

    def test_record_external_co_occurs_with_external(self):
        """AC-2/AC-6: both files reference record-external.py co-occurring
        with 'external' — proving the write step names the new helper, not
        just generic 'write external' prose."""
        for name, body in self._bodies().items():
            self.assertIsNotNone(
                re.search(r"(?is)record-external\.py.{0,200}external|"
                          r"external.{0,200}record-external\.py", body),
                "%s must reference record-external.py co-occurring with "
                "'external' (MAR-84 AC-2/AC-6)" % name)

    def test_per_child_failure_surfaced_never_aborts_batch(self):
        """AC-3: both files state a per-ticket sync failure is
        surfaced/reported and does not abort the batch — a
        'never...silently'/'surfaced' token co-occurring with a
        'continue'/'other children'/'does not abort' token."""
        for name, body in self._bodies().items():
            self.assertIsNotNone(
                re.search(r"(?is)(never.{0,40}silently|surfaced|reported)"
                          r".{0,400}(continue|other (ticket|child)|does not abort|"
                          r"never.{0,20}abort)|"
                          r"(continue|other (ticket|child)|does not abort|"
                          r"never.{0,20}abort).{0,400}"
                          r"(never.{0,40}silently|surfaced|reported)", body),
                "%s must state a per-ticket sync failure is surfaced and does "
                "not abort the batch (MAR-84 AC-3)" % name)

    def test_product_flow_exclusion_stated(self):
        """AC-4: both files explicitly state the sync set excludes
        product-flow delivery tickets."""
        for name, body in self._bodies().items():
            self.assertIsNotNone(
                re.search(r"(?is)product.flow.{0,300}(exclud|never sync|unsynced|"
                          r"not sync)|"
                          r"(exclud|never sync|unsynced|not sync).{0,300}product.flow",
                          body),
                "%s must state the sync set excludes product-flow delivery "
                "tickets (MAR-84 AC-4)" % name)

    def test_mar75_tokens_survive_the_loop_edit(self):
        """AC-5: the existing MAR-75 prose contract this spec's edits sit
        beside stays intact — re-run the exact assertions
        TestReconcileTicketIssueLinkage pins for create-ticket/SKILL.md, as a
        belt-and-suspenders regression guard co-located with this ticket's
        own test class."""
        body = read_skill_contract("create-ticket")
        # MAR-525 replaced the gh recipe with `acs.py tracker sync`, so the
        # co-location AC now reads against the command that performs it. The
        # `acs-ticket:` body line is unchanged prose and still pinned.
        self.assertIn("acs-ticket:", body)
        self.assertIsNotNone(
            re.search(r"(?s)tracker sync.{0,1500}issue creation|"
                      r"issue creation.{0,1500}tracker sync", body),
            "create-ticket/SKILL.md Step 5 must reach issue creation through "
            "`acs.py tracker sync` (MAR-84 AC-5 / MAR-75 AC-1, MAR-525)")
        calls = " | ".join(_sync_calls())
        self.assertIn(_ISSUE_CREATE, calls)
        self.assertIn("-f labels[]=ACS -f labels[]=task", calls)
        self.assertIn("/assignees -X POST", calls)
        self.assertIn("-F milestone=", calls)


class TestCreatePrInReviewStatus(unittest.TestCase):
    """MAR-102's acceptance criteria, re-pointed at the implementation
    (MAR-525 moved the Status resolution out of prose and into
    `acs_lib.forge`). Every AC below is the original one."""

    def status_fill(self, options, status_options=None):
        fields = {"fields": [{"id": "f-status", "name": "Status",
                              "dataType": "SINGLE_SELECT", "options": options}]}
        responses = dict(_PROJECT_RESPONSES)
        responses["gh project field-list"] = (0, json.dumps(fields), "")
        gh, findings = lib.Gh(responses=responses), []
        lib.project_fill(gh, {"tracker": {"github": {"owner": "acme", "project_number": 7}}},
                         {"id": "SHOP-1", "type": "task"},
                         "https://example.invalid/pull/42",
                         status_options or lib.PR_STATUS_OPTIONS, "project", findings)
        return gh, findings

    def test_create_pr_resolves_in_review_option_case_insensitively(self):
        """AC-1/AC-2: the option is matched case-insensitively, In Review
        first, else Review."""
        gh, _f = self.status_fill([{"id": "opt-x", "name": "iN rEvIeW"}])
        self.assertIn("--single-select-option-id opt-x", " | ".join(gh.calls))

        gh, _f = self.status_fill([{"id": "opt-r", "name": "review"}])
        self.assertIn("--single-select-option-id opt-r", " | ".join(gh.calls))

        gh, _f = self.status_fill([{"id": "opt-r", "name": "Review"},
                                   {"id": "opt-ir", "name": "In Review"}])
        self.assertIn("--single-select-option-id opt-ir", " | ".join(gh.calls),
                      "In Review must win when the board defines both")

    def test_create_pr_in_review_status_both_create_and_edit_paths(self):
        """AC-3: one call, reached identically however the PR came to exist --
        the skill places it after Record and passes the PR number."""
        body = " ".join(read(os.path.join(PLUGIN, "skills", "create-pr", "SKILL.md")).split())
        self.assertIn("Once the PR number is known", body)

    def test_create_pr_missing_in_review_option_is_info_finding(self):
        """AC-4: a board with neither option leaves Status UNCHANGED, adds one
        info finding, and says why it cannot be created for you."""
        gh, findings = self.status_fill([{"id": "opt-todo", "name": "Todo"}])
        self.assertFalse([c for c in gh.calls if "--single-select-option-id" in c])
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["severity"], "info")
        self.assertIn("In Review, Review", findings[0]["message"])
        self.assertIn("cannot be created through the gh CLI", findings[0]["message"])

    def test_create_pr_in_review_resolution_inside_guarded_block(self):
        """AC-5: the Status set is individually guarded like every other call
        -- a failure is a finding, never an abort of the fill."""
        responses = dict(_PROJECT_RESPONSES)
        responses["gh project item-edit"] = (1, "", "nope")
        gh, findings = lib.Gh(responses=responses), []
        lib.project_fill(gh, {"tracker": {"github": {"owner": "acme", "project_number": 7}}},
                         {"id": "SHOP-1", "type": "task"},
                         "https://example.invalid/pull/42", lib.PR_STATUS_OPTIONS,
                         "project", findings)
        self.assertTrue(findings)
        self.assertTrue(all(f["severity"] == "info" for f in findings))

    def test_create_pr_publish_reference_mirrors_in_review_resolution(self):
        """The publish reference (the charter the coordinator follows inline)
        reaches the same resolution through the same command rather than
        restating it."""
        body = read(os.path.join(PLUGIN, "skills", "create-pr", "references", "publish.md"))
        self.assertIn("pr metadata fill", body)
        self.assertIn("Status", body)


class TestCreatePrInReviewStatusDocs(unittest.TestCase):
    """MAR-102: pin the CHANGELOG + living-requirements documentation of the
    in-review Status resolution. Additive only, strictly on
    CHANGELOG.md/skills.md prose — no assertion here touches create-pr's
    SKILL.md apply-flow body (that surface belongs to
    TestCreatePrInReviewStatus)."""

    def _changelog(self):
        return read(os.path.join(PLUGIN, "CHANGELOG.md"))

    def _skills_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "skills.md"))

    def test_changelog_unreleased_mar102_entry(self):
        """AC-7: '(MAR-102)' must appear inside exactly one well-formed
        section span — [Unreleased] before the release cut, or a dated
        semver release section after it (sliced heading-to-heading, never
        matched via a bleed-through DOTALL window). The entry must also
        acknowledge the graceful-degradation wording."""
        body = self._changelog()
        spans = [m.start() for m in re.finditer(r"## \[[^\]]*\]", body)] + [len(body)]
        section = None
        for start, end in zip(spans, spans[1:]):
            candidate = body[start:end]
            if "(MAR-102)" in candidate:
                section = candidate
                break
        self.assertIsNotNone(
            section,
            "CHANGELOG.md must contain '(MAR-102)' inside a section span "
            "(MAR-102 AC-7)")
        heading = section[:section.index("\n")] if "\n" in section else section
        self.assertRegex(
            heading, r"## \[(Unreleased|\d+\.\d+\.\d+)\]",
            "the '(MAR-102)' entry must live under [Unreleased] or a dated "
            "semver release heading (MAR-102 AC-7; release cuts legitimately "
            "graduate the entry)")
        self.assertIsNotNone(
            re.search(r"(?i)In Review|info finding|unchanged", section),
            "the MAR-102 CHANGELOG entry must acknowledge the "
            "graceful-degradation wording (MAR-102 AC-2/AC-7)")

    def test_changelog_no_new_version_section(self):
        """AC-7: the section following [Unreleased] is still a well-formed
        dated semver release heading — this ticket does not bump the
        version."""
        body = self._changelog()
        unreleased_idx = body.find("## [Unreleased]")
        search_from = unreleased_idx + len("## [Unreleased]")
        next_heading = re.search(r"\n## \[[^\]]*\]", body[search_from:])
        self.assertIsNotNone(next_heading, "CHANGELOG.md must still have a dated section after [Unreleased]")
        next_heading_text = next_heading.group(0)
        self.assertRegex(next_heading_text, r"\n## \[\d+\.\d+\.\d+\]",
                         "the heading after [Unreleased] must be a dated semver "
                         "release section (MAR-102 AC-7: feature changesets never "
                         "insert version headings)")

    def test_skills_md_create_pr_section_has_mar102_standing_behavior(self):
        """AC-7: docs/requirements/functional/skills.md's '## 5. `/create-pr`' section
        carries a '(standing behavior, MAR-102)' bullet referencing the
        in-review Status resolution, and the pre-existing MAR-101 bullet
        remains untouched. MAR-103 retires the reviewers-ASSUMPTION clause
        (see the MAR-101 sibling assertion above) — this assertion is
        REWRITTEN (not deleted) to assert that retired state instead of the
        old bullet's persistence, per MAR-103 Spec 04's required
        regression-assertion update."""
        body = self._skills_req()
        section_start = body.index("## 5. `/create-pr`")
        section_end = body.index("## 6. `/merge-pr`")
        section = body[section_start:section_end]
        self.assertIn("(standing behavior, MAR-102)", section,
                      "docs/requirements/functional/skills.md '/create-pr' section must "
                      "carry a '(standing behavior, MAR-102)' bullet (MAR-102 AC-7)")
        self.assertIsNotNone(
            re.search(r"(?i)In Review", section),
            "the MAR-102 standing-behavior bullet must reference the "
            "In Review option (MAR-102 AC-7)")
        self.assertIn("(standing behavior, MAR-101)", section,
                      "the pre-existing MAR-101 standing-behavior bullet must "
                      "remain untouched (MAR-102 out-of-scope guard)")
        self.assertIsNone(
            re.search(r"(?s)reviewers\s+are left to repo conventions\.", section),
            "the retired reviewers-left-to-repo-conventions ASSUMPTION "
            "clause must be GONE from the '/create-pr' section (MAR-103 AC-6)")
        self.assertIsNotNone(
            re.search(r"(?is)CODEOWNERS.{0,300}(last-match-wins|author)|"
                      r"(last-match-wins|author).{0,300}CODEOWNERS", section),
            "the '/create-pr' section must carry the new Group-A "
            "CODEOWNERS-derived reviewers standing-behavior bullet "
            "(MAR-103 AC-2/AC-6)")

    def test_merge_pr_done_transition_unaffected(self):
        """AC-5: merge-pr/SKILL.md Step 2 cleanup still sets Status to Done
        — pins that this changeset leaves the Done transition intact and is
        not itself edited."""
        body = read(os.path.join(PLUGIN, "skills", "merge-pr", "SKILL.md"))
        self.assertIsNotNone(
            re.search(r"(?is)single-select-option-id.{0,200}Done|Done.{0,200}single-select-option-id", body),
            "merge-pr/SKILL.md must still set Project Status to Done via "
            "single-select-option-id in Step 2 cleanup (MAR-102 AC-5)")


class TestContractsMdDeliveryPathSection(unittest.TestCase):
    """MAR-107 (AC-6) pinned an additive sentence inside contracts.md's
    "Escalation-event audit trail (MAR-106)" section, naming the D4 detection
    point and the fold-boundary re-entry. ADR-0095 retired the event, the
    detection point and the boundary crossing together, so that section is
    gone and this pins what took its place: the two fields the path is
    recorded in, and the refusal that keeps it single."""

    #: contracts.md is one file per interface under lld/acs/api/ now; the
    #: delivery-path section is api/delivery-path.md.
    API_DIR = os.path.join(REPO_ROOT, "docs", "architecture", "lld", "acs", "api")

    def _contracts_body(self):
        return re.sub(r"\s+", " ", self._all_api())

    def _all_api(self):
        return "\n".join(read(os.path.join(self.API_DIR, n)) for n in sorted(os.listdir(self.API_DIR))
                         if n.endswith(".md") and not n.endswith(".evidence.md"))

    def _section(self):
        body = read(os.path.join(self.API_DIR, "delivery-path.md"))
        start = body.index("## Delivery path (ADR-0095)")
        nxt = re.search(r"\n## ", body[start + 1:])
        end = start + 1 + nxt.start() if nxt else len(body)
        return re.sub(r"\s+", " ", body[start:end])

    def test_the_section_declares_both_recorded_fields(self):
        section = self._section()
        self.assertIn("delivery_path", section)
        self.assertIn("delivery_path_reason", section)

    def test_the_section_names_where_the_path_lives_and_who_reads_it(self):
        """The path moved from a state file onto the PLAN: it is a property of
        the work, and the plan is the artifact that saw the work. A reader
        arriving with the old contract must find that out here."""
        section = self._section()
        self.assertIn("## Contract", section)
        self.assertIn("plan_contract", section)
        self.assertRegex(section, r"(?i)no `delivery:` block")
        self.assertRegex(section, r"(?i)`run\.json` records nothing about the path")

    def test_the_retired_event_is_recorded_as_retired(self):
        """A reader who knows the old contract must find out what happened to
        it here, rather than inferring it from the section's absence."""
        section = self._section()
        self.assertIn("escalations", section)
        self.assertIn("confirm_deescalation", section)
        self.assertRegex(section, r"(?i)All of it is retired")

    def test_the_retired_section_heading_is_gone(self):
        self.assertNotIn("## Escalation-event audit trail", self._all_api())


class TestChangelogMar107Entry(unittest.TestCase):
    """MAR-107 (AC-6): durable-invariant CHANGELOG entry — never pins the
    literal '[Unreleased]' string as a fixed anchor (the recurring
    release-cut gotcha hit at v0.3.5/v0.3.6; MAR-88/101/102 fixed style)."""

    def _changelog(self):
        return read(os.path.join(PLUGIN, "CHANGELOG.md"))

    def test_changelog_mar107_entry_in_topmost_section(self):
        """AC-6: '(MAR-107)' must appear inside the top-most changelog
        section span, whose heading is either [Unreleased] or a dated semver
        release heading (sliced heading-to-heading, never a literal
        '[Unreleased]' anchor)."""
        body = self._changelog()
        spans = [m.start() for m in re.finditer(r"## \[[^\]]*\]", body)] + [len(body)]
        section = None
        for start, end in zip(spans, spans[1:]):
            candidate = body[start:end]
            if "(MAR-107)" in candidate:
                section = candidate
                break
        self.assertIsNotNone(
            section,
            "CHANGELOG.md must contain '(MAR-107)' inside a section span "
            "(MAR-107 AC-6)")
        heading = section[:section.index("\n")] if "\n" in section else section
        self.assertRegex(
            heading, r"## \[(Unreleased|\d+\.\d+\.\d+)\]",
            "the '(MAR-107)' entry must live under [Unreleased] or a dated "
            "semver release heading (MAR-107 AC-6; release cuts legitimately "
            "graduate the entry)")



def _hook_pair_count():
    """The pre/post hook pair count, READ FROM DISK.

    This used to be a hand-typed literal ("x9", then "x10", then "x15"), and
    every skill added or retired needed someone to remember both halves. The
    count IS the number of pre-/post- script pairs, so deriving it means a
    skill added or retired moves the doc and the test together -- the same
    rule tests/acs/test_coverage_measurement_config.py applies to the
    .coveragerc omit list.
    """
    scripts = os.path.join(PLUGIN, "hooks", "scripts")
    pre = {f[len("pre-"):] for f in os.listdir(scripts)
           if f.startswith("pre-") and f.endswith(".py")}
    post = {f[len("post-"):] for f in os.listdir(scripts)
            if f.startswith("post-") and f.endswith(".py")}
    assert pre == post, "unpaired hook scripts: %r" % (pre ^ post,)
    return len(pre)


class TestCreateQualityDocConformance(unittest.TestCase):
    """MAR-112 spec 04 (AC-7): doc-conformance for the quality doc-set
    closure — skills.md's product-level section (the /acs:create-docs
    section until ADR-0124 removed that skill and its section with it),
    configuration.md's quality default (a quality_path key row until ADR-0102
    removed the key), and c4-component.md's own reachable-agent/pre-post-pair
    arithmetic.
    Structural string/regex assertions only."""

    def _skills_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "skills.md"))

    def _configuration(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "configuration.md"))

    def _c4_component(self):
        return read(os.path.join(REPO_ROOT, "docs", "architecture", "hld", "c4-component.md"))

    def test_configuration_md_documents_the_quality_default_not_a_key(self):
        """AC-7, inverted by ADR-0102: configuration.md used to carry a
        quality_path row in its Keys table. No key locates a document now, so
        the Keys table has no such row, and the document-locations table
        gives the quality set's conventional default, docs/quality/."""
        body = self._configuration()
        self.assertNotIn("quality_path", body,
                         "docs/requirements/functional/configuration.md must not "
                         "document the removed quality_path key (ADR-0102)")
        self.assertIsNotNone(
            re.search(r"\|\s*Quality\b[^\n]*\|[^\n]*`docs/quality/`", body),
            "docs/requirements/functional/configuration.md must give docs/quality/ "
            "as the quality set's default location (MAR-112 AC-7, ADR-0102)")

    def test_c4_component_triad_count_advanced(self):
        """AC-7 sub-check 1: the triad-count sentence reflects the current
        epic state. MAR-112/113 landed '8 active triads (24 agents)'; MAR-117
        advanced it to '9 active triads (27 agents in triads)'; MAR-118
        advanced it to '10 active triads (30 agents in triads)'; MAR-121
        advanced it to '11 active triads (33 agents in triads)'; MAR-143
        landed '12 active triads (36 agents in triads)'; MAR-160 is a later
        producer child (docs-sync, a WORKFLOW skill) and lands the same
        superseding arithmetic directly, per its own spec — so this
        assertion is updated in place to the superseding truth rather than
        asserting stale text."""
        body = self._c4_component()
        self.assertIn("— **40 agents**", body,
                      "c4-component.md must count the reflection-loop "
                      "skills' agents (ADR-0109/ADR-0122/ADR-0123/ADR-0124/ADR-0126/"
                      "ADR-0134/ADR-0137/ADR-0138/ADR-0145/ADR-0152: 40 = 46 files less code's implementer, review-code's two "
                      "roles, audit-design's gap analyst and audit-security's "
                      "auditor and adjudicator)")
        self.assertNotIn("8 active triads (24 agents)", body,
                         "c4-component.md must not retain the stale "
                         "'8 active triads (24 agents)' text (MAR-112/113 AC-7)")

    def test_c4_component_reachable_agents_advanced(self):
        """AC-7 sub-check 2: in a bounded window AFTER the triad-count
        sentence, the reachable-agents figure matches the current epic state
        (see test_c4_component_triad_count_advanced) -- a partial edit (triad
        line bumped, reachable line left stale) must fail loudly."""
        body = self._c4_component()
        triad_idx = body.index("— **40 agents**")
        window = body[triad_idx:triad_idx + 1600]
        self.assertIn("46 agent files, all reachable", window,
                      "c4-component.md must read '46 agent files, all reachable' "
                      "in the window after the triad-count sentence "
                      "(MAR-112/113 AC-7, superseded by MAR-143/MAR-160)")
        self.assertNotIn("27 reachable agents", window,
                         "c4-component.md must not retain the stale "
                         "'27 reachable agents' text in that window (MAR-112/113 AC-7)")

    def test_c4_component_dispatch_pair_count_advanced(self):
        """AC-7 sub-check 3: the pre/post hook component descriptions name the
        pair count that is actually on disk, and no stale literal survives.

        The count is DERIVED, not pinned: "x9", "x10" and "x15" were each the
        true number once, and each outlived it. See _hook_pair_count."""
        body = self._c4_component()
        self.assertIn("x%d" % _hook_pair_count(), body,
                      "c4-component.md's pre/post hook component descriptions "
                      "must name the pair count on disk (MAR-112 AC-7)")
        for stale in ("x9", "x10", "x15"):
            if stale == "x%d" % _hook_pair_count():
                continue
            self.assertNotIn(stale, body,
                             "c4-component.md must not retain the stale %s "
                             "pre/post hook pair count" % stale)


class TestCreateQualityChangelogEntry(unittest.TestCase):
    """MAR-112 spec 04 (AC-9): durable-invariant CHANGELOG entry -- never
    pins the literal '[Unreleased]' string as a fixed anchor (the recurring
    release-cut gotcha; constraint changelog_gotcha)."""

    def _changelog(self):
        return read(os.path.join(PLUGIN, "CHANGELOG.md"))

    def test_changelog_mar112_entry_in_topmost_section(self):
        """AC-9: '(MAR-112)' must appear inside exactly one well-formed
        section span, whose heading is either [Unreleased] or a dated semver
        release heading (sliced heading-to-heading, never a literal
        '[Unreleased]' anchor), and the section mentions create-quality or
        quality_path."""
        body = self._changelog()
        spans = [m.start() for m in re.finditer(r"## \[[^\]]*\]", body)] + [len(body)]
        section = None
        for start, end in zip(spans, spans[1:]):
            candidate = body[start:end]
            if "(MAR-112)" in candidate:
                section = candidate
                break
        self.assertIsNotNone(
            section,
            "CHANGELOG.md must contain '(MAR-112)' inside a section span "
            "(MAR-112 AC-9)")
        heading = section[:section.index("\n")] if "\n" in section else section
        self.assertRegex(
            heading, r"## \[(Unreleased|\d+\.\d+\.\d+)\]",
            "the '(MAR-112)' entry must live under [Unreleased] or a dated "
            "semver release heading (MAR-112 AC-9; release cuts legitimately "
            "graduate the entry)")
        self.assertIsNotNone(
            re.search(r"(?i)create-quality|quality_path", section),
            "the MAR-112 CHANGELOG entry must mention create-quality or "
            "quality_path (MAR-112 AC-9)")


class TestCreateOperationsDocConformance(unittest.TestCase):
    """MAR-113 spec 04 (AC-7): doc-conformance for the /acs:create-operations
    doc-set closure — skills.md's new product-level section, configuration.md's
    operations default (an operations_path key row until ADR-0102 removed the
    key), and c4-component.md's own +1 triad/reachable-agent/pre-post-pair
    arithmetic. Structural string/regex assertions only."""

    def _skills_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "skills.md"))

    def _configuration(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "configuration.md"))

    def _c4_component(self):
        return read(os.path.join(REPO_ROOT, "docs", "architecture", "hld", "c4-component.md"))

    def test_configuration_md_documents_the_operations_default_not_a_key(self):
        """AC-7, inverted by ADR-0102: configuration.md used to carry an
        operations_path row in its Keys table. No key locates a document now,
        so the Keys table has no such row, and the document-locations table
        gives the operations set's conventional default, docs/operations/."""
        body = self._configuration()
        self.assertNotIn("operations_path", body,
                         "docs/requirements/functional/configuration.md must not "
                         "document the removed operations_path key (ADR-0102)")
        self.assertIsNotNone(
            re.search(r"\|[^\n]*\boperations\b[^\n]*\|[^\n]*`docs/operations/`", body),
            "docs/requirements/functional/configuration.md must give docs/operations/ "
            "as the operations set's default location (MAR-113 AC-7, ADR-0102)")

    def test_c4_component_triad_count_advanced(self):
        """AC-7 sub-check 1: the triad-count sentence reflects the current
        epic state. MAR-113 landed '8 active triads (24 agents)'; MAR-117
        advanced it to '9 active triads (27 agents in triads)'; MAR-118
        advanced it to '10 active triads (30 agents in triads)'; MAR-121
        advanced it to '11 active triads (33 agents in triads)'; MAR-143
        landed '12 active triads (36 agents in triads)'; MAR-160 is a later
        producer child (docs-sync, a WORKFLOW skill) and lands the same
        superseding arithmetic directly, per its own spec — so this
        assertion is updated in place to the superseding truth rather than
        asserting stale text."""
        body = self._c4_component()
        self.assertIn("— **40 agents**", body,
                      "c4-component.md must advance to '12 active triads "
                      "(36 agents in triads)' (MAR-113 AC-7, superseded by "
                      "MAR-143/MAR-160)")
        self.assertNotIn("8 active triads (24 agents)", body,
                         "c4-component.md must not retain the stale "
                         "'8 active triads (24 agents)' text (MAR-113 AC-7)")

    def test_c4_component_reachable_agents_advanced(self):
        """AC-7 sub-check 2: in a bounded window AFTER the triad-count
        sentence, the reachable-agents figure matches the current epic state
        -- a partial edit (triad line bumped, reachable line left stale)
        must fail loudly."""
        body = self._c4_component()
        triad_idx = body.index("— **40 agents**")
        window = body[triad_idx:triad_idx + 1600]
        self.assertIn("46 agent files, all reachable", window,
                      "c4-component.md must advance to '43 agent files, all reachable' "
                      "in the window after the triad-count sentence "
                      "(MAR-113 AC-7, superseded by MAR-143/MAR-160)")
        self.assertNotIn("27 reachable agents", window,
                         "c4-component.md must not retain the stale "
                         "'27 reachable agents' text in that window (MAR-113 AC-7)")

    def test_c4_component_dispatch_pair_count_advanced(self):
        """AC-7 sub-check 3: the same derived pair count, from this skill's
        side of the contract (MAR-113 AC-7)."""
        body = self._c4_component()
        self.assertIn("x%d" % _hook_pair_count(), body)
        for stale in ("x9", "x10", "x15"):
            if stale == "x%d" % _hook_pair_count():
                continue
            self.assertNotIn(stale, body, stale)


class TestCreateOperationsChangelogEntry(unittest.TestCase):
    """MAR-113 spec 04 (AC-9): durable-invariant CHANGELOG entry -- never
    pins the literal '[Unreleased]' string as a fixed anchor (the recurring
    release-cut gotcha; constraint changelog_gotcha)."""

    def _changelog(self):
        return read(os.path.join(PLUGIN, "CHANGELOG.md"))

    def test_changelog_mar113_entry_in_topmost_section(self):
        """AC-9: '(MAR-113)' must appear inside exactly one well-formed
        section span, whose heading is either [Unreleased] or a dated semver
        release heading (sliced heading-to-heading, never a literal
        '[Unreleased]' anchor), and the section mentions create-operations or
        operations_path."""
        body = self._changelog()
        spans = [m.start() for m in re.finditer(r"## \[[^\]]*\]", body)] + [len(body)]
        section = None
        for start, end in zip(spans, spans[1:]):
            candidate = body[start:end]
            if "(MAR-113)" in candidate:
                section = candidate
                break
        self.assertIsNotNone(
            section,
            "CHANGELOG.md must contain '(MAR-113)' inside a section span "
            "(MAR-113 AC-9)")
        heading = section[:section.index("\n")] if "\n" in section else section
        self.assertRegex(
            heading, r"## \[(Unreleased|\d+\.\d+\.\d+)\]",
            "the '(MAR-113)' entry must live under [Unreleased] or a dated "
            "semver release heading (MAR-113 AC-9; release cuts legitimately "
            "graduate the entry)")
        self.assertIsNotNone(
            re.search(r"(?i)create-operations|operations_path", section),
            "the MAR-113 CHANGELOG entry must mention create-operations or "
            "operations_path (MAR-113 AC-9)")


class TestCreateTicketAcDodGateDocs(unittest.TestCase):
    """MAR-157 spec 01: pin the docs/requirements/functional/skills.md
    living-requirements mirror of the AC/DoD substantiveness gate added to
    create-ticket/SKILL.md's Step 1/Step 2 (ADR 0007 same-diff doc-sync
    discipline)."""

    def _skills_req(self):
        return read(os.path.join(REPO_ROOT, "docs", "requirements", "functional", "skills.md"))

    def test_skills_md_create_ticket_section_has_ac_dod_substantiveness_bullet(self):
        """MAR-157: '## 1. `/create-ticket`' section must document Step 1
        flagging non-concrete/non-testable acceptance_criteria (root and
        epic fan-out), Step 2 surfacing flagged entries and blocking
        finalization absent explicit confirmation, and no new subagent."""
        body = self._skills_req()
        section_start = body.index("## 1. `/create-ticket`")
        section_end = body.index("## 2. `/create-tech-design`")
        section = body[section_start:section_end]
        self.assertIsNotNone(
            re.search(r"(?is)(concrete|testable).{0,300}acceptance_criteria"
                      r"|acceptance_criteria.{0,300}(concrete|testable)", section),
            "MAR-157: skills.md '/create-ticket' section must document the "
            "Step 1 non-concrete/non-testable acceptance_criteria flag")
        self.assertIsNotNone(
            re.search(r"(?is)epic.{0,300}(concrete|testable)"
                      r"|(concrete|testable).{0,300}epic", section),
            "MAR-157: skills.md '/create-ticket' section must document that "
            "the concreteness/testability check also covers epic child fan-out")
        self.assertIsNotNone(
            re.search(r"(?is)flagged.{0,300}(finaliz\w*)|finaliz\w*.{0,300}flagged",
                      section),
            "MAR-157: skills.md '/create-ticket' section must document that "
            "flagged entries block finalization absent explicit confirmation")
        self.assertIsNotNone(
            re.search(r"(?is)no new subagent", section),
            "MAR-157: skills.md '/create-ticket' section must state no new "
            "subagent is introduced for this check")



class TestDocsSyncSkillStructure(unittest.TestCase):
    """MAR-160 AC-1/AC-2/AC-3/AC-6: docs-sync is a new hooked triad skill
    (SKILL.md + 3 agents + pre-/post-docs-sync.py) standing up spec 01 --
    structural existence/shape, the AC-3 five-input contract documented in
    the planner, the AC-2 no-branch/no-commit/no-new-PR mechanics (ADR-0127:
    only /acs:create-pr branches and commits), and the AC-6
    no-new-settings-keys guard."""

    def _skill_body(self):
        return read(os.path.join(PLUGIN, "skills", "docs-sync", "SKILL.md"))

    def _agent_body(self, role):
        return read(os.path.join(PLUGIN, "agents", "docs-sync-%s.md" % role))

    def _hook_body(self, prefix):
        return read(os.path.join(PLUGIN, "hooks", "scripts", "%s-docs-sync.py" % prefix))

    # ------------------------------------------------------------------ AC-1

    def test_skill_md_exists_with_required_sections(self):
        body = self._skill_body()
        for heading in ("## Start", "## Resume & reconcile", "## Reflection loop",
                        "## Finish", "## Completion report"):
            self.assertIn(heading, body, heading)

    def test_the_agent_files_exist(self):
        for role in ("doc-updater", "drift-reviewer"):
            self.assertTrue(
                os.path.isfile(os.path.join(PLUGIN, "agents", "docs-sync-%s.md" % role)),
                "docs-sync-%s.md must exist" % role)

    def test_hook_scripts_exist_and_call_generic_dispatch(self):
        self.assertIn('run_pre("docs-sync")', self._hook_body("pre"))
        self.assertIn('run_post("docs-sync")', self._hook_body("post"))

    # ------------------------------------------------------------------ AC-3

    def test_doc_updater_documents_the_input_contract(self):
        """The code-side inputs follow /acs:code's roles: its implementer
        reports, and -- since /acs:code has no verifier -- the changeset
        review's verdict in place of the old code-verify.md."""
        body = self._agent_body("doc-updater")
        for token in ("acs.py\" changes diff --patch", "result.json", "docs_updated", "problems"):
            self.assertIn(token, body, token)
        # The committed-range diff is named only to forbid it: the change is
        # uncommitted, so `git diff <default>...HEAD` is silently empty.
        self.assertIn("Never `git diff <default_branch>...HEAD`", body)
        self.assertRegex(body, r"steps/code/iter-.*/implementer\*\.json")
        self.assertIn("steps/review-code/verdict.json", body)

    # ------------------------------------------------------------------ AC-2

    def test_start_section_has_no_branch_or_pr_creation_call(self):
        body = self._skill_body()
        start = body[body.index("## Start"):body.index("## Resume & reconcile")]
        self.assertNotIn("create_branch", start)
        self.assertNotIn("gh pr create", start)

    def test_start_section_has_no_branch_precondition_and_never_commits(self):
        """ADR-0127 replaced the AC-2 branch confirmation: docs-sync works on
        whatever is checked out, refuses on no recorded branch, and never
        creates a branch, commits or opens a PR."""
        body = self._skill_body()
        start = body[body.index("## Start"):body.index("## Resume & reconcile")]
        self.assertIn("**No branch precondition.**", start)
        self.assertNotIn("states.branch", start)
        self.assertIsNotNone(
            re.search(r"(?i)never creates? a (new )?branch", start),
            "docs-sync/SKILL.md's Start section must state it never creates "
            "a branch (AC-2)")
        self.assertRegex(start, r"NEVER stages or commits")
        self.assertRegex(start, r"NEVER opens a PR")

    # ------------------------------------------------------------------ AC-6

    def test_settings_schema_has_no_formats_or_enforcement_block(self):
        schema_path = os.path.join(PLUGIN, "schemas", "settings.schema.json")
        with open(schema_path, encoding="utf-8") as fh:
            schema = json.load(fh)
        for gone in ("formats", "enforcement"):
            self.assertNotIn(gone, schema["properties"])


class TestStateWritesGoThroughAcsWrite(unittest.TestCase):
    """ADR-0136: acs's workspace lives in the MAIN checkout. A session in a
    worktree is refused any Write/Edit there, so a coordinator writes every
    workspace file -- its result document first -- through `acs.py write` and
    a quoted heredoc, never the Write tool."""

    HOOKED = sorted(
        os.path.basename(p)[len("post-"):-len(".py")]
        for p in glob.glob(os.path.join(PLUGIN, "hooks", "scripts", "post-*.py")))

    def test_every_hooked_skill_writes_its_result_through_acs_write(self):
        self.assertIn("code", self.HOOKED)
        for skill in self.HOOKED:
            with self.subTest(skill=skill):
                paths = [path for path, _ in acs_writes(skill_contract(skill))]
                self.assertIn("steps/%s/result.json" % skill, paths)

    def test_the_finish_examples_are_json_documents(self):
        for skill in self.HOOKED:
            for path, body in acs_writes(skill_contract(skill)):
                if path.endswith("result.json") and body.lstrip().startswith("{"):
                    with self.subTest(skill=skill):
                        self.assertIsInstance(json.loads(body), dict)

    def test_no_skill_writes_state_with_the_write_tool(self):
        for path in sorted(glob.glob(os.path.join(PLUGIN, "skills", "*", "SKILL.md"))
                           + glob.glob(os.path.join(PLUGIN, "skills", "*", "references", "*.md"))):
            body = read(path)
            rel = os.path.relpath(path, PLUGIN)
            self.assertNotIn("with the Write tool", body, rel)
            self.assertNotIn("rewrite it (Write)", body, rel)


if __name__ == "__main__":
    unittest.main()
