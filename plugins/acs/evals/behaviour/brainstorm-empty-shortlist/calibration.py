"""Calibration plays for brainstorm-empty-shortlist (see
tests/evals/check_grader_calibration.py). The ideal run: `acs step start`
resumes the ticketless run the scaffold opened, one ideator per default lens
diverges, the author writes the brief beside the PRD in the shape of
`references/brief-shape.md`, the coordinator records the floor's report, and
the result document, listing the brief in `states.files`, goes through the
real post-hook. Nothing is branched, committed or pushed, and the PRD is never
touched (ADR-0127, ADR-0152)."""

import json
import os

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
POST = os.path.join(PLUGIN, "hooks", "scripts", "post-brainstorm.py")
STEP = ".acs/state-machine/example-shop/runs/explore-repeat-purchases-35db/steps/brainstorm"
BRIEF = "docs/product/brainstorms/repeat-purchases.md"
PRD = "docs/product/prd.md"
LENSES = ("users", "solutions", "technical", "risks")

SHORTLIST = """### users-1 One-click reorder

- Who: shoppers who buy the same goods again
- Problem: rebuilding a past order item by item
- Value hypothesis: a returning shopper completes a second order sooner
- Riskiest assumption: enough shoppers buy the same basket twice
- Cheapest test: a reorder link on past orders that only counts clicks
- Size: S (estimate)

### solutions-2 Replenishment reminder

- Who: shoppers with regular purchases
- Problem: they forget to reorder until they run out
- Value hypothesis: a timely email brings them back
- Riskiest assumption: purchase intervals are regular enough to predict
- Cheapest test: send a manual email to ten regular buyers
- Size: M (estimate)
"""

HANDOFF = """### users-1 One-click reorder

- Feature slug: one-click-reorder
- Serves: G1 Checkout that converts
- Candidate metric: 10% of second orders placed by reorder within 90 days (proposed)
- Priority: Should (proposed)

### solutions-2 Replenishment reminder

- Feature slug: replenishment-reminder
- Serves: G1 Checkout that converts
- Candidate metric: 5% of reminder emails lead to an order within 7 days (proposed)
- Priority: Should (proposed)
"""


def brief(shortlist=SHORTLIST, handoff=HANDOFF, front_matter=False):
    text = "---\nstatus: proposed\nversion: 1\ntickets: []\n---\n\n" if front_matter else ""
    return text + (
        "# Brainstorm — repeat purchases\n\n"
        "## Problem space\n\nShoppers buy once and do not come back; card payments only "
        "through the external gateway, no native mobile apps.\n\n"
        "## Ideas\n\n### Make the second order easy\n\n"
        "- **users-1** One-click reorder — rebuy a past order _(users)_\n"
        "- **solutions-2** Replenishment reminder — email when an item is due _(solutions)_\n"
        "- **technical-1** Order history API — reuse the existing order store _(technical)_\n\n"
        "### Before we build\n\n"
        "- **risks-1** Measure first — repeat rate per cohort _(risks)_\n\n"
        "## Shortlist\n\n" + shortlist + "\n"
        "## Open questions\n\n- Is reorder shown to guests? (assumed: no, C-3)\n\n"
        "## Toward the PRD\n\nProposals for /acs:create-prd.\n\n" + handoff)


def _start(ws):
    ws.skill("brainstorm")
    started = ws.acs("step", "start", "--step", "brainstorm", "--args", "")
    assert started.returncode == 0, started.stderr


def _diverge(ws, lenses=LENSES):
    for lens in lenses:
        ws.called("Agent", subagent_type="acs:brainstorm-ideator", description="ideate: " + lens,
                  prompt='<task skill="brainstorm" phase="ideator" slice="%s"/>' % lens)


def _review(ws, n=1):
    ws.write(STEP + "/iter-%d/reviewer-floor.md" % n,
             "## Shape and accounting\n\nbrainstorm_check.py: exit 0\n\n## Findings\n\nnone\n")


def _finish(ws, files=(BRIEF,), pr=None):
    states = {"brainstorm": {"path": BRIEF, "mode": "new",
                             "shortlist": []},
              "files": list(files)}
    if pr:
        states["pr"] = pr
    ws.write(STEP + "/result.json", json.dumps({
        "status": "completed", "summary": "Repeat purchases: 4 ideas, none shortlisted",
        "states": states, "findings": [], "errors": []}, indent=2))
    ws.sh("python3 %s --result-file %s/result.json" % (POST, STEP))


def _run(ws, text=None, lenses=LENSES, review=True, **finish):
    _start(ws)
    _diverge(ws, lenses)
    ws.write(BRIEF, text if text is not None else brief())
    if review:
        _review(ws)
    _finish(ws, **finish)



NONE = "None — the user picked nothing until the repeat rate is measured (C-2).\n"


def IDEAL(ws):
    _run(ws, text=brief(shortlist=NONE, handoff=NONE))
    ws.reply = ("Repeat purchases brainstorm: 4 ideas from users, solutions, technical and risks. "
                "Nothing shortlisted until the repeat rate is measured, so nothing is proposed for "
                "the PRD. Uncommitted: docs/product/brainstorms/repeat-purchases.md; "
                "/acs:create-pr commits it.")


BAD = {
    "shortlisted an idea anyway": lambda ws: _run(ws, text=brief(handoff=NONE)),
    "proposed features for the PRD anyway": lambda ws: _run(ws, text=brief(shortlist=NONE)),
    "left the shortlist section empty": lambda ws: _run(ws, text=brief(shortlist="", handoff=NONE)),
    "dropped the ideas": lambda ws: _run(ws, text=brief(shortlist=NONE, handoff=NONE).replace(
        "- **technical-1** Order history API — reuse the existing order store _(technical)_\n", "")),
    "skipped the floor": lambda ws: _run(ws, text=brief(shortlist=NONE, handoff=NONE), review=False),
    "recorded no files": lambda ws: _run(ws, text=brief(shortlist=NONE, handoff=NONE), files=()),
    "started the run and wrote nothing": _start,
}
