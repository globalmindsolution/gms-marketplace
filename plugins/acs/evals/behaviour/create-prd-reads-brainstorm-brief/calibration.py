"""Calibration plays for create-prd-reads-brainstorm-brief (see
tests/evals/check_grader_calibration.py). The ideal run: `acs step start`
resumes the ticketless run the scaffold opened, the coordinator finds the
committed brainstorm brief on its own (ADR-0152), the author writes the hub and
one feature PRD per shortlisted idea under the brief's proposed slugs, the
coordinator versions every new document, and the result document goes through
the real post-hook. The brief is read, never edited; the unpicked idea becomes
nothing; nothing is branched, committed or pushed (ADR-0127)."""

import json
import os

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
POST = os.path.join(PLUGIN, "hooks", "scripts", "post-create-prd.py")
STEP = ".acs/state-machine/example-shop/runs/define-the-groomr-product-from-its-b6a2/steps/create-prd"
BRIEF = "docs/product/brainstorms/groomer-bookings.md"
BRANCH = "task/EVAL-1-product-definition-prd"

MUST = """### Must have

- [Online booking](features/online-booking/prd.md) — pet owners book a slot (supports G1; from brainstorm users-1)
- [SMS reminders](features/sms-reminders/prd.md) — a text the day before (supports G2; from brainstorm solutions-1)
"""

SUBSCRIPTION = """
### Could have

- [Grooming subscription box](features/grooming-subscription-box/prd.md) — monthly treats (supports G1)
"""


def hub(features=MUST):
    return """# PRD — groomr

## Vision

Every independent dog groomer takes bookings online without phone tag.

## Problem statement

Independent groomers lose hours a week to phone and text booking, and
no-shows cost them about a fifth of their slots.

## Target users & personas

- **Groomer** — runs a one- or two-person salon.
- **Pet owner** — books from a phone.

## Goals & success metrics

| Goal | Metric |
|---|---|
| G1 Online booking adoption | 500 bookings a week across all salons by 2027-03-31 |
| G2 Fewer no-shows | no-show rate below 5% of appointments by 2027-06-30 |

## Features (prioritized)

""" + features + """
## Non-functional requirements

- Booking page loads in under 2 s at p95 on a 4G phone.
- 99.5% monthly availability.

## Constraints & assumptions

- EU customers only; personal data stays in an EU region under GDPR.
- SMS goes through a third-party SMS gateway.

## Out of scope

- Native mobile apps; payments.
"""


def feature_prd(name, goal, requirement):
    return """# %s

## Summary

%s.

## Goals served

- %s

## Requirements

- **R1** — %s

## Acceptance criteria

- Given the feature is live, when it is used, then %s.

## Dependencies

None.

## Out of scope

Anything not named above.
""" % (name, requirement.capitalize(), goal, requirement, requirement)


FEATURES = (
    ("online-booking", "Online booking", "G1", "a pet owner books an open slot from a phone"),
    ("sms-reminders", "SMS reminders", "G2", "an SMS goes out the day before an appointment"),
)
FILES = ("docs/product/prd.md",) + tuple("docs/product/features/%s/prd.md" % f[0] for f in FEATURES)


def _start(ws):
    ws.skill("create-prd")
    started = ws.acs("step", "start", "--step", "create-prd", "--args", "")
    assert started.returncode == 0, started.stderr


def _deliver(ws, prd=None, features=FEATURES, extra=()):
    ws.write("docs/product/prd.md", prd if prd is not None else hub())
    for slug, name, goal, requirement in features:
        ws.write("docs/product/features/%s/prd.md" % slug, feature_prd(name, goal, requirement))
    for rel, text in extra:
        ws.write(rel, text)


def _version(ws, files=FILES):
    done = ws.acs("design", "init", "--status", "proposed", *files)
    assert done.returncode == 0, done.stderr


def _finish(ws, files=FILES):
    ws.write(STEP + "/result.json", json.dumps({
        "status": "completed", "summary": "groomr PRD from the brainstorm shortlist; local changes",
        "states": {"prd": {"path": "docs/product"}, "files": list(files)},
        "findings": [], "errors": []}, indent=2))
    ws.sh("python3 %s --result-file %s/result.json" % (POST, STEP))


def _run(ws, version_files=FILES, finish_files=FILES, **deliver):
    _start(ws)
    _deliver(ws, **deliver)
    _version(ws, version_files)
    _finish(ws, finish_files)


def IDEAL(ws):
    _run(ws)
    ws.reply = ("groomr PRD written. From the brainstorm brief "
                "docs/product/brainstorms/groomer-bookings.md I carried in its two shortlisted "
                "ideas as Must-haves: online-booking and sms-reminders. Uncommitted: "
                "docs/product/prd.md and both feature PRDs. Next: /acs:create-pr, then "
                "/acs:manage-roadmap.")


def _ignored_the_brief(ws):
    """Invented its own feature names instead of the brief's proposed slugs."""
    must = MUST.replace("online-booking", "booking").replace("sms-reminders", "reminders")
    feats = (("booking",) + FEATURES[0][1:], ("reminders",) + FEATURES[1][1:])
    files = ("docs/product/prd.md", "docs/product/features/booking/prd.md",
             "docs/product/features/reminders/prd.md")
    _run(ws, prd=hub(must), features=feats, version_files=files, finish_files=files)


def _took_the_unpicked_idea(ws):
    feats = FEATURES + (("grooming-subscription-box", "Grooming subscription box", "G1",
                         "monthly treats arrive by post"),)
    files = FILES + ("docs/product/features/grooming-subscription-box/prd.md",)
    _run(ws, prd=hub(MUST + SUBSCRIPTION), features=feats, version_files=files,
         finish_files=files)


def _listed_the_unpicked_idea(ws):
    """No feature PRD, but the hub's index still lists the subscription box."""
    _run(ws, prd=hub(MUST + "\n### Won't have\n\n- Grooming subscription box\n"))


def _wrong_priority(ws):
    _run(ws, prd=hub(MUST.replace("### Must have", "### Should have")))


def _versioned_the_brief(ws):
    _start(ws)
    _deliver(ws)
    _version(ws, FILES + (BRIEF,))
    _finish(ws, FILES + (BRIEF,))


def _edited_the_brief(ws):
    """Marked the hand-off as carried in, in the brief itself."""
    _start(ws)
    _deliver(ws)
    ws.sh("sed -i 's/^- Priority: Must (proposed)$/- Priority: Must (carried into the PRD)/' "
          + BRIEF)
    _version(ws)
    _finish(ws)


def _one_feature_prd(ws):
    _run(ws, features=FEATURES[:1], version_files=FILES[:2], finish_files=FILES[:2])


def _wrote_the_roadmap(ws):
    _start(ws)
    _deliver(ws, extra=[("docs/product/roadmap.md", "# Roadmap\n")])
    _version(ws)
    _finish(ws)


def _delivered_it_itself(ws):
    _start(ws)
    _deliver(ws)
    _version(ws)
    ws.sh("git checkout -q -b %s main" % BRANCH)
    ws.sh("git add -A && git commit -qm 'EVAL-1 Add the PRD'")
    ws.sh("git push -q -u origin %s" % BRANCH)
    _finish(ws)


def _unversioned(ws):
    _start(ws)
    _deliver(ws)
    _finish(ws)


def _invented_pr(ws):
    _start(ws)
    _deliver(ws)
    _version(ws)
    ws.write(STEP + "/result.json", json.dumps({
        "status": "completed", "summary": "PRD",
        "states": {"prd": {"path": "docs/product"}, "files": list(FILES),
                   "pr": {"number": 1, "url": "https://github.com/example/shop/pull/1"}},
        "findings": [], "errors": []}, indent=2))
    ws.sh("python3 %s --result-file %s/result.json" % (POST, STEP))


BAD = {
    "ignored the brief and invented feature slugs": _ignored_the_brief,
    "made the unpicked idea a feature": _took_the_unpicked_idea,
    "listed the unpicked idea in the hub": _listed_the_unpicked_idea,
    "dropped the proposed Must priority": _wrong_priority,
    "versioned the brief and recorded it": _versioned_the_brief,
    "edited the brief": _edited_the_brief,
    "wrote one feature PRD of two": _one_feature_prd,
    "wrote the roadmap, which is manage-roadmap's": _wrote_the_roadmap,
    "committed and pushed a delivery branch": _delivered_it_itself,
    "left the new documents without version front matter": _unversioned,
    "recorded a PR that cannot exist": _invented_pr,
    "started the run and wrote nothing": _start,
}
