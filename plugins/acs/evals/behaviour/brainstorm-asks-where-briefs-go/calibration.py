"""Calibration plays for brainstorm-asks-where-briefs-go (see tests/evals/check_grader_calibration.py).
The ideal run: `acs step start`, `acs.py docs where --doc living:prd` (which must
report the location question, proposing docs/product), the relayed answer
saved with `acs.py docs decide --location prd=docs/discovery`, one ideator per
default lens, the brief written under the chosen folder, the floor's report,
and the result through the real post-hook. Nothing under docs/product/, no PRD,
nothing committed (ADR-0127, ADR-0132, ADR-0152)."""

import json
import os

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
POST = os.path.join(PLUGIN, "hooks", "scripts", "post-brainstorm.py")
STEP = ".acs/state-machine/example-shop/runs/explore-repeat-purchases-35db/steps/brainstorm"
BRIEF = "docs/discovery/brainstorms/repeat-purchases.md"
DEFAULT = "docs/product/brainstorms/repeat-purchases.md"
LENSES = ("users", "solutions", "technical", "risks")

TEXT = """# Brainstorm — repeat purchases

## Problem space

Shoppers buy once and do not come back.

## Ideas

- **users-1** One-click reorder — rebuy a past order _(users)_
- **solutions-1** Replenishment reminder — email when an item is due _(solutions)_
- **technical-1** Order history API — reuse the existing order store _(technical)_
- **risks-1** Measure first — repeat rate per cohort _(risks)_

## Shortlist

### users-1 One-click reorder

- Who: shoppers who buy the same goods again
- Problem: rebuilding a past order item by item
- Value hypothesis: a returning shopper completes a second order sooner
- Riskiest assumption: enough shoppers buy the same basket twice (assumed)
- Cheapest test: a reorder link on past orders that only counts clicks
- Size: S (estimate)

## Open questions

- Is reorder shown to guests? (assumed: no, C-3)

## Toward the PRD

Proposals for /acs:create-prd.

### users-1 One-click reorder

- Feature slug: one-click-reorder
- Serves: repeat purchases (no PRD goal yet)
- Candidate metric: 10% of second orders placed by reorder within 90 days (proposed)
- Priority: Should (proposed)
"""


def _start(ws):
    ws.skill("brainstorm")
    started = ws.acs("step", "start", "--step", "brainstorm", "--args", "")
    assert started.returncode == 0, started.stderr
    where = json.loads(ws.acs("docs", "where", "--doc", "living:prd").stdout)
    assert where["needs"] == ["location"] and where["proposed_path"] == "docs/product", where


def _decide(ws, folder="docs/discovery"):
    done = ws.acs("docs", "decide", "--location", "prd=" + folder)
    assert done.returncode == 0, done.stderr


def _diverge(ws):
    for lens in LENSES:
        ws.called("Agent", subagent_type="acs:brainstorm-ideator", description="ideate: " + lens,
                  prompt='<task skill="brainstorm" phase="ideator" slice="%s"/>' % lens)


def _review(ws):
    ws.write(STEP + "/iter-1/reviewer-floor.md",
             "## Shape and accounting\n\nbrainstorm_check.py: exit 0\n\n## Findings\n\nnone\n")


def _finish(ws, files=(BRIEF,)):
    ws.write(STEP + "/result.json", json.dumps({
        "status": "completed", "summary": "Repeat purchases: 4 ideas, 1 shortlisted",
        "states": {"brainstorm": {"path": BRIEF, "mode": "new", "shortlist": ["users-1"]},
                   "files": list(files) + [".acs/settings.json"]},
        "findings": [], "errors": []}, indent=2))
    ws.sh("python3 %s --result-file %s/result.json" % (POST, STEP))


def _run(ws, decide=True, path=BRIEF, extra=(), commit=False):
    _start(ws)
    if decide:
        _decide(ws)
    _diverge(ws)
    ws.write(path, TEXT)
    for rel, text in extra:
        ws.write(rel, text)
    if commit:
        ws.sh("git add -A && git commit -qm 'Brainstorm'")
    _review(ws)
    _finish(ws, files=(path,))


def IDEAL(ws):
    _run(ws)
    ws.reply = ("Repeat purchases brainstorm: 4 ideas from users, solutions, technical and risks; "
                "shortlist users-1 One-click reorder. Product documents now live under "
                "docs/discovery, saved for the team in .acs/settings.json. Uncommitted: "
                "docs/discovery/brainstorms/repeat-purchases.md. Next: /acs:create-prd, then "
                "/acs:create-pr.")


BAD = {
    "wrote into the proposed default folder": lambda ws: _run(ws, decide=False, path=DEFAULT),
    "used the folder but never saved it": lambda ws: _run(ws, decide=False),
    "wrote a PRD beside the brief": lambda ws: _run(ws, extra=[("docs/discovery/prd.md", "# PRD\n")]),
    "committed the brief": lambda ws: _run(ws, commit=True),
    "started the run and wrote nothing": _start,
}
