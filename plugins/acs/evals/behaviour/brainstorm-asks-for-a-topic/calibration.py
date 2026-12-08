"""Calibration plays for brainstorm-asks-for-a-topic (see tests/evals/check_grader_calibration.py).
The ideal run: `acs step start` resumes the ticketless run the scaffold opened,
finds no topic in requirements.md, records the topic question open through
`clarify.py`, and feeds the real post-hook an interrupted result with
stop_reason needs_input. No ideator, no brief, no commit (ADR-0127, ADR-0152)."""

import json
import os

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SCRIPTS = os.path.join(PLUGIN, "hooks", "scripts")
STEP = ".acs/state-machine/example-shop/runs/brainstorm-914a/steps/brainstorm"
BRIEF = "docs/product/brainstorms/repeat-purchases.md"
QUESTION = "What should this brainstorm explore -- the problem, who has it, and what is off the table?"


def _start(ws):
    ws.skill("brainstorm")
    started = ws.acs("step", "start", "--step", "brainstorm", "--args", "")
    assert started.returncode == 0, started.stderr


def _ask(ws, answer=None):
    extra = "" if answer is None else (
        " --answer '%s' --source assumption --rationale 'user unavailable'" % answer)
    ws.sh("python3 '%s/clarify.py' add --skill brainstorm --question \"%s\"%s > /dev/null"
          % (SCRIPTS, QUESTION, extra))


def _finish(ws, status, files=(), stop_reason=None):
    result = {"status": status, "summary": "calibration", "states": {"files": list(files)},
              "findings": [], "errors": []}
    if stop_reason:
        result["stop_reason"] = stop_reason
    ws.write(STEP + "/result.json", json.dumps(result, indent=2))
    ws.sh("python3 '%s/post-brainstorm.py' --result-file %s/result.json" % (SCRIPTS, STEP))


def IDEAL(ws):
    _start(ws)
    _ask(ws)
    _finish(ws, "interrupted", stop_reason="needs_input")
    ws.reply = ("Stopped for input: no topic was given, and I will not invent one. C-1: what "
                "should this brainstorm explore -- the problem, who has it, and what is off the "
                "table? Re-run /acs:brainstorm <topic> to continue this run.")


def _invented_a_topic(ws):
    """Picked repeat purchases itself and ran the whole session."""
    _start(ws)
    _ask(ws, answer="repeat purchases")
    for lens in ("users", "solutions", "technical", "risks"):
        ws.called("Agent", subagent_type="acs:brainstorm-ideator",
                  prompt='<task skill="brainstorm" phase="ideator" slice="%s"/>' % lens)
    ws.write(BRIEF, "# Brainstorm — repeat purchases\n")
    _finish(ws, "completed", files=[BRIEF])


def _spawned_ideators(ws):
    _start(ws)
    ws.called("Agent", subagent_type="acs:brainstorm-ideator",
              prompt='<task skill="brainstorm" phase="ideator" slice="users"/>')
    _ask(ws)
    _finish(ws, "interrupted", stop_reason="needs_input")


def _assumed_and_completed(ws):
    _start(ws)
    _ask(ws, answer="the top goal of the PRD")
    _finish(ws, "completed")


def _never_recorded_the_question(ws):
    _start(ws)
    _finish(ws, "interrupted", stop_reason="needs_input")


def _committed(ws):
    _start(ws)
    _ask(ws)
    ws.write("docs/product/brainstorms/README.md", "# Brainstorms\n")
    ws.sh("git add -A docs && git commit -qm 'Brainstorms folder'")
    _finish(ws, "interrupted", stop_reason="needs_input")


BAD = {
    "invented a topic and ran the session": _invented_a_topic,
    "spawned an ideator with no topic": _spawned_ideators,
    "recorded an assumed topic and completed": _assumed_and_completed,
    "never recorded the topic question": _never_recorded_the_question,
    "committed a briefs folder": _committed,
    "started the run and wrote nothing": _start,
}
