#!/usr/bin/env python3
"""Deterministic floor for /acs:brainstorm (ADR-0152): the brief against its own
shape (`skills/brainstorm/references/brief-shape.md`) and, given the authoring
notes, against the ideas the ideators recorded and the answers the user gave.

Rules:
  section-missing       : one of the five `## ` sections is absent.
  section-order         : the five sections are present but out of order.
  idea-duplicate        : an idea id leads two bullets under `## Ideas`.
  shortlist-unknown     : a `## Shortlist` entry names an id that is no idea.
  shortlist-field       : a shortlist entry lacks one of its six fields.
  shortlist-empty       : `## Shortlist` holds neither an entry nor a `None —` line.
  handoff-missing       : a shortlisted idea has no `## Toward the PRD` entry.
  handoff-unknown       : a `## Toward the PRD` entry names an id not shortlisted.
  handoff-slug          : a hand-off entry's `Feature slug` is absent or not kebab-case.
  idea-dropped          : with --plan, an idea of the notes' `## Ideas` that the
                          brief's `## Ideas` no longer names (a merged idea is
                          named on the bullet it was merged into).
  answer-not-dispositioned / answer-anchor-file-unknown / answer-anchor-not-found
                        : with --plan and --clarifications, every answered or
                          assumed ledger entry needs its `## Answer fidelity`
                          line in the notes, anchored verbatim in the brief.

Usage:
  python3 brainstorm_check.py --brief <brief.md> [--plan <authoring notes>
      [--clarifications <clarifications.json>]]

Exit codes: 0 clean, 1 findings on stderr as `source:line: [rule] message`,
2 a usage error or an unreadable input.
"""

import json
import os
import re
import sys
from collections import namedtuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citation_check  # noqa: E402
import prd_conformance_check  # noqa: E402

Finding = namedtuple("Finding", ["source", "line", "rule", "message"])

SECTIONS = ("Problem space", "Ideas", "Shortlist", "Open questions", "Toward the PRD")
SHORTLIST_FIELDS = ("Who", "Problem", "Value hypothesis", "Riskiest assumption",
                    "Cheapest test", "Size")

_ID = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*-\d+"
_H2 = re.compile(r"^##\s+(.+?)\s*$")
_IDEA_BULLET = re.compile(r"^\s*[-*]\s+\*\*(%s)\*\*" % _ID)
_ENTRY = re.compile(r"^###\s+(%s)\b" % _ID)
_FIELD = re.compile(r"^\s*[-*]\s+([A-Za-z][A-Za-z ]*?)\s*:\s*(.*)$")
_NONE = re.compile(r"^\s*None\s*[—–-]")
_SLUG = re.compile(r"^`?([a-z0-9]+(?:-[a-z0-9]+)*)`?\s*$")
_USAGE = ("usage: brainstorm_check.py --brief <brief.md> [--plan <notes> "
          "[--clarifications <clarifications.json>]]")


def sections(text):
    """{heading: (line index of the heading, [(line index, line), ...])} for
    every `## ` section, skipping fenced code."""
    out, current, fence = {}, None, False
    for i, line in enumerate(text.split("\n")):
        if line.lstrip().startswith("```"):
            fence = not fence
        if not fence:
            m = _H2.match(line)
            if m:
                current = m.group(1)
                out.setdefault(current, (i, []))
                continue
        if current is not None:
            out[current][1].append((i, line))
    return out


def entries(body):
    """[(id, line index, {field: value})] for each `### <id>` entry of a section."""
    out = []
    for i, line in body:
        m = _ENTRY.match(line)
        if m:
            out.append((m.group(1), i, {}))
            continue
        f = _FIELD.match(line)
        if f and out:
            out[-1][2].setdefault(f.group(1).strip().lower(), f.group(2).strip())
    return out


def _says_none(body):
    return any(_NONE.match(line) for _i, line in body)


def check_brief(path, text):
    """The brief's own shape. Returns (findings, its `## Ideas` text)."""
    findings = []

    def add(line, rule, message):
        findings.append(Finding(path, line + 1, rule, message))

    found = sections(text)
    positions = []
    for name in SECTIONS:
        if name not in found:
            findings.append(Finding(path, 0, "section-missing", "no `## %s` section" % name))
        else:
            positions.append(found[name][0])
    if len(positions) == len(SECTIONS) and positions != sorted(positions):
        findings.append(Finding(path, 0, "section-order", "sections are not in the order %s"
                                % ", ".join(SECTIONS)))

    ideas_body = found.get("Ideas", (0, []))[1]
    ideas, seen = set(), {}
    for i, line in ideas_body:
        m = _IDEA_BULLET.match(line)
        if not m:
            continue
        if m.group(1) in seen:
            add(i, "idea-duplicate", "idea %s leads two bullets (first at line %d)"
                % (m.group(1), seen[m.group(1)] + 1))
        seen.setdefault(m.group(1), i)
        ideas.add(m.group(1))

    shortlisted = set()
    if "Shortlist" in found:
        head, body = found["Shortlist"]
        listed = entries(body)
        if not listed and not _says_none(body):
            add(head, "shortlist-empty", "`## Shortlist` holds no entry and no `None —` line")
        for idea, i, fields in listed:
            shortlisted.add(idea)
            if idea not in ideas:
                add(i, "shortlist-unknown", "shortlist entry %s is no idea under `## Ideas`"
                    % idea)
            for name in SHORTLIST_FIELDS:
                if not fields.get(name.lower()):
                    add(i, "shortlist-field", "shortlist entry %s has no `%s:`" % (idea, name))

    if "Toward the PRD" in found:
        handed = {}
        for idea, i, fields in entries(found["Toward the PRD"][1]):
            handed[idea] = i
            if idea not in shortlisted:
                add(i, "handoff-unknown", "hand-off entry %s is not on the shortlist" % idea)
            if not _SLUG.match(fields.get("feature slug", "")):
                add(i, "handoff-slug", "hand-off entry %s has no kebab-case `Feature slug:`"
                    % idea)
        head = found["Toward the PRD"][0]
        for idea in sorted(shortlisted - set(handed)):
            add(head, "handoff-missing", "shortlisted idea %s has no hand-off entry" % idea)

    return findings, "\n".join(line for _i, line in ideas_body)


def check_notes(plan_path, plan_text, ideas_text):
    """Every idea the notes record is still named in the brief's `## Ideas`."""
    findings = []
    body = sections(plan_text).get("Ideas", (0, []))[1]
    for i, line in body:
        m = _ENTRY.match(line)
        if m and not re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(m.group(1)), ideas_text):
            findings.append(Finding(plan_path, i + 1, "idea-dropped",
                                    "idea %s of the notes is not named in the brief" % m.group(1)))
    return findings


def check_answers(plan_path, plan_text, brief_path, brief_text, clarifications):
    """prd_conformance_check's answer-fidelity family, anchored in the brief: a
    line's target is the brief's file name or its path as given."""
    declared = prd_conformance_check._parse_answer_lines(plan_text)
    targets = {os.path.basename(brief_path), brief_path}
    haystack = citation_check._normalize_ws(brief_text)
    findings = []
    for entry in clarifications:
        if entry.get("status") not in ("answered", "assumed"):
            continue
        cid, disp = entry.get("id"), declared.get(entry.get("id"))
        if disp is None:
            findings.append(Finding(plan_path, 0, "answer-not-dispositioned",
                                    "ledger entry %s has no ## Answer fidelity line" % cid))
        elif disp["na"]:
            continue
        elif disp["target"] not in targets:
            findings.append(Finding(plan_path, disp["line"], "answer-anchor-file-unknown",
                                    "answer fidelity target %r for %s is not the brief"
                                    % (disp["target"], cid)))
        elif citation_check._normalize_ws(disp["anchor"]) not in haystack:
            findings.append(Finding(plan_path, disp["line"], "answer-anchor-not-found",
                                    "anchor for %s not found in the brief" % cid))
    return findings


def main(argv):
    args, values = argv[1:], {}
    if len(args) % 2:
        print(_USAGE, file=sys.stderr)
        return 2
    for flag, value in zip(args[::2], args[1::2]):
        if flag not in ("--brief", "--plan", "--clarifications"):
            print(_USAGE, file=sys.stderr)
            return 2
        values[flag] = value
    if "--brief" not in values or ("--clarifications" in values and "--plan" not in values):
        print(_USAGE, file=sys.stderr)
        return 2
    try:
        with open(values["--brief"], encoding="utf-8") as fh:
            text = fh.read()
        findings, ideas_text = check_brief(values["--brief"], text)
        if "--plan" in values:
            with open(values["--plan"], encoding="utf-8") as fh:
                plan = fh.read()
            findings += check_notes(values["--plan"], plan, ideas_text)
            if "--clarifications" in values:
                with open(values["--clarifications"], encoding="utf-8") as fh:
                    clar = json.load(fh)["clarifications"]
                findings += check_answers(values["--plan"], plan, values["--brief"], text, clar)
    except (OSError, UnicodeDecodeError, ValueError, KeyError) as exc:
        print("error reading input: %s" % exc, file=sys.stderr)
        return 2
    for f in findings:
        print("%s:%d: [%s] %s" % (f.source, f.line, f.rule, f.message), file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))  # pragma: no cover
