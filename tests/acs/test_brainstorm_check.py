"""ADR-0152: /acs:brainstorm's deterministic floor, `brainstorm_check.py`.

The brief is held to its own shape (`skills/brainstorm/references/brief-shape.md`):
five sections in order, every idea by a unique id, a shortlist of real ideas each
with its six fields and its hand-off entry. Given the notes, no idea an ideator
recorded may vanish from the brief, and every answer the user gave is anchored in it.

Run:  python3 -m unittest tests.acs.test_brainstorm_check -v
"""

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acs_case import SCRIPTS  # noqa: E402

sys.path.insert(0, SCRIPTS)
import brainstorm_check  # noqa: E402

BRIEF = """# Brainstorm — wishlist

## Problem space

Shoppers lose items between sessions (C-1).

## Ideas

### Keep it for later

- **users-1** Saved-for-later list — park items without losing them _(users)_
- **solutions-1** Shareable wishlists — a link a friend can buy from _(solutions; merges users-2)_

### Cheap wins

- **risks-1** Do nothing — measure abandoned carts first _(risks)_

## Shortlist

### users-1 Saved-for-later list

- Who: returning shoppers
- Problem: carts expire between sessions
- Value hypothesis: more returning shoppers complete a purchase
- Riskiest assumption: shoppers come back to a list at all
- Cheapest test: a save button that only counts clicks for two weeks
- Size: M (estimate)

## Open questions

- Is the list private by default?

## Toward the PRD

Proposals for /acs:create-prd.

### users-1 Saved-for-later list

- Feature slug: saved-for-later
- Serves: more completed purchases
- Candidate metric: 15% of returning shoppers use it within 90 days (proposed)
- Priority: Should (proposed)
"""

NOTES = """# Brainstorm notes

## Problem space

<!-- slice: users -->
Shoppers lose items (requirements.md:3).

## Ideas

<!-- slice: users -->
### users-1 Saved-for-later list
- Pitch: park items
### users-2 Share a list
- Pitch: send it to a friend
<!-- slice: solutions -->
### solutions-1 Shareable wishlists
- Pitch: a link
<!-- slice: risks -->
### risks-1 Do nothing
- Pitch: measure first

## Answer fidelity

- C-1 — wishlist.md — "Shoppers lose items between sessions"
- C-2 — wishlist.md — "### users-1 Saved-for-later list"
- C-3 N/A: the PRD folder, which writes no text in the brief
"""

LEDGER = {"clarifications": [
    {"id": "C-1", "status": "answered"},
    {"id": "C-2", "status": "answered"},
    {"id": "C-3", "status": "assumed"},
    {"id": "C-4", "status": "open"},
]}


class BrainstormCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.brief = self.put("wishlist.md", BRIEF)
        self.notes = self.put("authoring.md", NOTES)
        self.ledger = self.put("clarifications.json", json.dumps(LEDGER))

    def put(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def run_main(self, *args):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = brainstorm_check.main(["brainstorm_check.py"] + list(args))
        return code, err.getvalue()

    def rules(self, brief=BRIEF, notes=None, ledger=None):
        path = self.put("wishlist.md", brief)
        args = ["--brief", path]
        if notes is not None:
            args += ["--plan", self.put("authoring.md", notes)]
        if ledger is not None:
            args += ["--clarifications", self.put("clarifications.json", json.dumps(ledger))]
        _code, err = self.run_main(*args)
        return sorted(line.split("[", 1)[1].split("]", 1)[0]
                      for line in err.splitlines() if "[" in line)

    def test_the_reference_brief_notes_and_ledger_are_clean(self):
        code, err = self.run_main("--brief", self.brief, "--plan", self.notes,
                                  "--clarifications", self.ledger)
        self.assertEqual((code, err), (0, ""))

    def test_a_missing_section(self):
        brief = BRIEF.replace("## Open questions\n\n- Is the list private by default?\n\n", "")
        self.assertEqual(self.rules(brief), ["section-missing"])

    def test_sections_out_of_order(self):
        problem = "## Problem space\n\nShoppers lose items between sessions (C-1).\n\n"
        brief = BRIEF.replace(problem, "") + "\n" + problem
        self.assertEqual(self.rules(brief), ["section-order"])

    def test_a_duplicate_idea_id(self):
        brief = BRIEF.replace("- **risks-1** Do nothing", "- **users-1** Do nothing")
        self.assertEqual(self.rules(brief), ["idea-duplicate"])

    def test_a_shortlist_entry_that_is_no_idea(self):
        brief = BRIEF.replace("### users-1 Saved-for-later list\n\n- Who",
                              "### users-9 Saved-for-later list\n\n- Who")
        self.assertEqual(self.rules(brief),
                         ["handoff-missing", "handoff-unknown", "shortlist-unknown"])

    def test_a_shortlist_entry_without_its_riskiest_assumption(self):
        brief = BRIEF.replace("- Riskiest assumption: shoppers come back to a list at all\n", "")
        self.assertEqual(self.rules(brief), ["shortlist-field"])

    def test_an_empty_shortlist_needs_a_none_line(self):
        start = BRIEF.index("## Shortlist")
        end = BRIEF.index("## Open questions")
        toward = BRIEF.index("## Toward the PRD")
        bare = BRIEF[:start] + "## Shortlist\n\n" + BRIEF[end:toward] + "## Toward the PRD\n\nNone.\n"
        self.assertEqual(self.rules(bare), ["shortlist-empty"])
        said = bare.replace("## Shortlist\n\n", "## Shortlist\n\nNone — C-2 picked nothing yet.\n\n")
        self.assertEqual(self.rules(said), [])

    def test_a_shortlisted_idea_without_a_hand_off(self):
        brief = BRIEF[:BRIEF.index("### users-1", BRIEF.index("## Toward the PRD"))]
        self.assertEqual(self.rules(brief), ["handoff-missing"])

    def test_a_hand_off_slug_must_be_kebab_case(self):
        self.assertEqual(self.rules(BRIEF.replace("Feature slug: saved-for-later",
                                                  "Feature slug: Saved For Later")),
                         ["handoff-slug"])
        self.assertEqual(self.rules(BRIEF.replace("Feature slug: saved-for-later",
                                                  "Feature slug: `saved-for-later`")), [])

    def test_a_fenced_heading_is_not_a_section(self):
        brief = BRIEF + "\n```markdown\n## Ideas\n- **users-1** again\n```\n"
        self.assertEqual(self.rules(brief), [])

    def test_an_idea_of_the_notes_dropped_from_the_brief(self):
        brief = BRIEF.replace(" _(solutions; merges users-2)_", " _(solutions)_")
        self.assertEqual(self.rules(brief, NOTES), ["idea-dropped"])
        self.assertEqual(self.rules(BRIEF, NOTES), [])

    def test_an_id_is_matched_whole(self):
        """`users-1` named does not stand in for `users-12`."""
        notes = NOTES.replace("### users-2 Share a list", "### users-12 Share a list")
        self.assertEqual(self.rules(BRIEF, notes), ["idea-dropped"])

    def test_answer_fidelity(self):
        self.assertEqual(self.rules(BRIEF, NOTES, LEDGER), [])
        self.assertEqual(
            self.rules(BRIEF, NOTES.replace("- C-1 — wishlist.md — \"Shoppers lose items "
                                            "between sessions\"\n", ""), LEDGER),
            ["answer-not-dispositioned"])
        self.assertEqual(
            self.rules(BRIEF, NOTES.replace("C-1 — wishlist.md", "C-1 — prd.md"), LEDGER),
            ["answer-anchor-file-unknown"])
        self.assertEqual(
            self.rules(BRIEF, NOTES.replace("between sessions\"", "every week\""), LEDGER),
            ["answer-anchor-not-found"])

    def test_the_brief_path_as_given_is_a_target_too(self):
        notes = NOTES.replace("C-1 — wishlist.md", "C-1 — %s" % self.brief)
        self.assertEqual(self.rules(BRIEF, notes, LEDGER), [])

    def test_usage_errors_exit_2(self):
        self.assertEqual(self.run_main()[0], 2)
        self.assertEqual(self.run_main("--brief")[0], 2)
        self.assertEqual(self.run_main("--roadmap", self.brief)[0], 2)
        self.assertEqual(self.run_main("--brief", self.brief,
                                       "--clarifications", self.ledger)[0], 2)

    def test_an_unreadable_input_exits_2(self):
        code, err = self.run_main("--brief", os.path.join(self.tmp, "missing.md"))
        self.assertEqual(code, 2)
        self.assertIn("error reading input", err)
        bad = self.put("bad.json", "{")
        self.assertEqual(self.run_main("--brief", self.brief, "--plan", self.notes,
                                       "--clarifications", bad)[0], 2)

    def test_findings_exit_1_with_source_and_line(self):
        brief = self.put("wishlist.md", BRIEF.replace("Feature slug: saved-for-later",
                                                      "Feature slug:"))
        code, err = self.run_main("--brief", brief)
        self.assertEqual(code, 1)
        self.assertRegex(err, r"wishlist\.md:\d+: \[handoff-slug\] ")


if __name__ == "__main__":
    unittest.main()
