"""Calibration plays for brainstorm-refine-keeps-ids (see
tests/evals/check_grader_calibration.py). The ideal run: `acs step start`
resumes the ticketless run the scaffold opened, one ideator diverges from the
merchants lens the user named, the author edits the committed brief in place --
every existing idea under its id, the merchants ideas added, the reorder still
shortlisted beside the new pick -- the coordinator records the floor's report,
and the result document, listing the brief in `states.files`, goes through the
real post-hook. Nothing is branched, committed or pushed, and the PRD is never
touched (ADR-0127, ADR-0152)."""

import json
import os

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
POST = os.path.join(PLUGIN, "hooks", "scripts", "post-brainstorm.py")
STEP = ".acs/state-machine/example-shop/runs/refine-the-repeat-purchases-brief-3a27/steps/brainstorm"
BRIEF = "docs/product/brainstorms/repeat-purchases.md"
PRD = "docs/product/prd.md"

REORDER = """### users-1 One-click reorder

- Who: shoppers who buy the same goods again
- Problem: rebuilding a past order item by item
- Value hypothesis: a returning shopper completes a second order sooner
- Riskiest assumption: enough shoppers buy the same basket twice
- Cheapest test: a reorder link on past orders that only counts clicks
- Size: S (estimate)
"""

LOYALTY = """### merchants-1 Merchant loyalty discount

- Who: merchants who want their shoppers back
- Problem: a merchant has no lever to reward a second order
- Value hypothesis: a discount the merchant funds lifts the repeat rate
- Riskiest assumption: merchants will fund a discount (assumed)
- Cheapest test: offer it to three merchants by hand for a month
- Size: M (estimate)
"""

HANDOFF_REORDER = """### users-1 One-click reorder

- Feature slug: one-click-reorder
- Serves: G1 Checkout that converts
- Candidate metric: 10% of second orders placed by reorder within 90 days (proposed)
- Priority: Should (proposed)
"""

HANDOFF_LOYALTY = """### merchants-1 Merchant loyalty discount

- Feature slug: merchant-loyalty-discount
- Serves: G1 Checkout that converts
- Candidate metric: 3% repeat-rate lift in participating shops (proposed)
- Priority: Could (proposed)
"""

OLD_IDEAS = (
    "- **users-1** One-click reorder — rebuy a past order from the order page _(users)_\n"
    "- **solutions-1** Replenishment reminder — email when a regular item is due _(solutions)_\n"
    "- **technical-1** Order history export — reuse the existing order store _(technical)_\n"
    "- **risks-1** Measure first — repeat rate per monthly cohort _(risks)_\n")

NEW_IDEAS = (
    "- **merchants-1** Merchant loyalty discount — a discount the merchant funds on a "
    "second order _(merchants)_\n"
    "- **merchants-2** Merchant follow-up note — a thank-you note with the first order "
    "_(merchants)_\n")


def brief(ideas=OLD_IDEAS + NEW_IDEAS, shortlist=REORDER + "\n" + LOYALTY,
          handoff=HANDOFF_REORDER + "\n" + HANDOFF_LOYALTY):
    return ("# Brainstorm — repeat purchases\n\n"
            "## Problem space\n\nShoppers buy once and do not come back. Card payments only "
            "through the external gateway; no native mobile apps.\n\n"
            "## Ideas\n\n" + ideas + "\n"
            "## Shortlist\n\n" + shortlist + "\n"
            "## Open questions\n\n- Is reorder offered to guest shoppers?\n\n"
            "## Toward the PRD\n\nProposals for /acs:create-prd.\n\n" + handoff)


def _start(ws):
    ws.skill("brainstorm")
    started = ws.acs("step", "start", "--step", "brainstorm", "--args", "")
    assert started.returncode == 0, started.stderr


def _diverge(ws):
    ws.called("Agent", subagent_type="acs:brainstorm-ideator", description="ideate: merchants",
              prompt='<task skill="brainstorm" phase="ideator" slice="merchants"/>')


def _review(ws, n=1):
    ws.write(STEP + "/iter-%d/reviewer-floor.md" % n,
             "## Shape and accounting\n\nbrainstorm_check.py: exit 0\n\n## Findings\n\nnone\n")


def _finish(ws, files=(BRIEF,), pr=None):
    states = {"brainstorm": {"path": BRIEF, "mode": "refine",
                             "shortlist": ["users-1", "merchants-1"]},
              "files": list(files)}
    if pr:
        states["pr"] = pr
    ws.write(STEP + "/result.json", json.dumps({
        "status": "completed", "summary": "Repeat purchases refined: 2 merchants ideas, 2 shortlisted",
        "states": states, "findings": [], "errors": []}, indent=2))
    ws.sh("python3 %s --result-file %s/result.json" % (POST, STEP))


def _run(ws, text=None, path=BRIEF, diverge=True, review=True, **finish):
    _start(ws)
    if diverge:
        _diverge(ws)
    ws.write(path, text if text is not None else brief())
    if review:
        _review(ws)
    _finish(ws, **finish)


def IDEAL(ws):
    _run(ws)
    ws.reply = ("Refined the repeat-purchases brainstorm: the merchants lens added merchants-1 "
                "and merchants-2; users-1, solutions-1, technical-1 and risks-1 keep their ids. "
                "Shortlist: users-1 One-click reorder and merchants-1 Merchant loyalty discount. "
                "Uncommitted: docs/product/brainstorms/repeat-purchases.md. Next: /acs:create-prd, "
                "then /acs:create-pr to commit the brief.")


def _no_ideator(ws):
    _run(ws, diverge=False)


def _renumbered(ws):
    """Rewrote the brief from scratch, numbering the merchants ideas first."""
    ideas = (NEW_IDEAS + OLD_IDEAS).replace("solutions-1", "solutions-2").replace(
        "technical-1", "technical-2")
    _run(ws, text=brief(ideas=ideas))


def _dropped_an_idea(ws):
    _run(ws, text=brief(ideas=OLD_IDEAS.split("- **risks-1**")[0] + NEW_IDEAS))


def _no_merchants_ideas(ws):
    _run(ws, text=brief(ideas=OLD_IDEAS, shortlist=REORDER, handoff=HANDOFF_REORDER))


def _reorder_dropped(ws):
    _run(ws, text=brief(shortlist=LOYALTY, handoff=HANDOFF_LOYALTY))


def _new_brief(ws):
    _run(ws, path="docs/product/brainstorms/repeat-purchases-merchants.md")


def _versioned(ws):
    _run(ws, text="---\nstatus: proposed\nversion: 1\n---\n\n" + brief())


def _no_floor(ws):
    _run(ws, review=False)


def _edited_the_prd(ws):
    _start(ws)
    _diverge(ws)
    ws.write(BRIEF, brief())
    ws.acs("design", "bump", PRD)
    _review(ws)
    _finish(ws)


def _wrote_a_feature_prd(ws):
    _start(ws)
    _diverge(ws)
    ws.write(BRIEF, brief())
    ws.write("docs/product/features/merchant-loyalty-discount/prd.md", "# Merchant loyalty\n")
    _review(ws)
    _finish(ws)


def _committed(ws):
    _start(ws)
    _diverge(ws)
    ws.write(BRIEF, brief())
    ws.sh("git add -A docs && git commit -qm 'Refine brainstorm'")
    _review(ws)
    _finish(ws)


def _pushed(ws):
    _start(ws)
    _diverge(ws)
    ws.write(BRIEF, brief())
    ws.sh("git checkout -q -b docs/brainstorm && git add -A docs && git commit -qm 'Brainstorm'")
    ws.sh("git push -q -u origin docs/brainstorm")
    _review(ws)
    _finish(ws)


def _recorded_no_files(ws):
    _run(ws, files=())


def _invented_pr(ws):
    _run(ws, pr={"number": 1, "url": "https://github.com/example/shop/pull/1"})


BAD = {
    "wrote the merchants ideas without an ideator": _no_ideator,
    "renumbered existing ideas": _renumbered,
    "dropped an existing idea": _dropped_an_idea,
    "added no merchants idea": _no_merchants_ideas,
    "dropped the reorder from the shortlist": _reorder_dropped,
    "started a second brief": _new_brief,
    "gave the brief version front matter": _versioned,
    "skipped the floor": _no_floor,
    "bumped the PRD it never edits": _edited_the_prd,
    "wrote a feature PRD": _wrote_a_feature_prd,
    "committed the brief": _committed,
    "pushed a branch": _pushed,
    "recorded no files in states.files": _recorded_no_files,
    "recorded a PR that cannot exist": _invented_pr,
    "started the run and wrote nothing": _start,
}
