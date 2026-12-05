"""acs_lib._common — extracted from acs_lib.py by MAR-522."""


import fnmatch
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
# The scripts dir, one level up from this package. Done ONCE, here: the
# facade imports _common first, so every sibling import in the package
# (claude_code_adapter in repo, markdown_headings in planrules) resolves
# without each module pushing its own duplicate entry onto sys.path.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import claude_code_adapter as cc  # noqa: E402



# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

# ADR-0145: manage-roadmap owns roadmap.md beside the PRD, ticketless like them.
# ADR-0152: brainstorm writes its brief before the PRD, ticketless like them.
PRODUCT_SKILLS = ["brainstorm", "create-prd", "manage-roadmap", "create-architecture"]
# The ticket-flow skills. The Build/Test additions (analyze-ticket,
# create-impl-plan, create-test-docs, create-e2e-tests) join here rather than
# in a sixth list: they are ticket-scoped like the rest, so
# `flow = "product" if skill in PRODUCT_SKILLS else "ticket"` stays right, and
# HOOKED_SKILLS keeps its three-way shape. Their ORDER lives in
# workflows/ship.yaml, never in this list -- a list position buys nothing.
# ADR-0138 added breakdown-ticket beside create-ticket: it mints a parent's
# children, so like create-ticket it is hooked yet no step of ship.yaml.
WORKFLOW_SKILLS = ["create-ticket", "breakdown-ticket", "analyze-requirements",
                   "create-impl-plan",
                   "create-test-docs", "code", "review-code",
                   "docs-sync", "create-e2e-tests", "run-e2e-tests", "create-pr",
                   "merge-pr", "audit-design", "audit-security"]
# The Design skills: any subject (ADR-0128, epics included), no run position.
# ADR-0134 moved create-api-contract here from WORKFLOW_SKILLS -- an API
# contract is a Design document (`lld/<f>/api/<interface>.md`) written before
# or without a plan, so it is no step of ship.yaml. ADR-0135 renamed
# create-design to create-tech-design -- the hand-off design that snapshots
# the living LLD the other three write -- so it is listed last, in the order
# the Design phase runs them.
PLANNING_SKILLS = ["create-api-contract", "create-data-design", "create-flows",
                   "create-tech-design"]
# The Audit skills (ADR-0122/0123): ticketless and read-only. `step start` opens
# (or resumes) a run over the invocation for them, and their post-hook concludes
# it, so no ticket and no workflow step is ever needed.
AUDIT_SKILLS = ["audit-design", "audit-security"]
HOOKED_SKILLS = PRODUCT_SKILLS + WORKFLOW_SKILLS + PLANNING_SKILLS
# `code`'s four delivery-path legs (ADR-0095). Each is a real Skill-tool call
# and must pass the SAME gate `code` passes -- but it is NOT in HOOKED_SKILLS,
# because that list means "owns its own pre-/post- hook scripts and agents" and
# a leg owns neither. It is gated AS its entry point: dispatch.py resolves the
# leg to `code` before looking up the gate, which is the honest reading -- a leg
# is an implementation of the `code` step, not a step of its own.
#
# Everything a leg writes on disk is `code`'s: it starts with
# `acs step start --step code`, so `steps/code/`, its state.json, the `code`
# ledger key and `post-code.py` are shared by all four. The leg name exists in
# exactly three places -- the Skill invocation, this mapping, and the `leg`
# field the run records so the trail says which one ran.
CODE_PATH_LEGS = ["code-trivial", "code-small", "code-standard", "code-complex"]
#: {leg: the skill whose gate, hooks and state it runs under}.
LEG_ENTRY_POINTS = {leg: "code" for leg in CODE_PATH_LEGS}
# `run-e2e-tests` is HOOKED, not unhooked: it is a step of `ship.yaml` with its
# own pre/post pair, so there is one mode (§3.11), not the "not really a
# pipeline skill in its default mode" framing it carried while it was the
# `test` alias. That alias went with it (§6): the directory is deleted, and a
# name in a list with no directory behind it is a name nothing can resolve.
UNHOOKED_SKILLS = ["setup", "ship", "handoff", "update", "release", "set-doc-status"]

#: A step's states (§4.3). `skipped` never existed here; `handed_off` did, and
#: it is gone -- it named a REASON rather than a state, and the reason is now
#: `stop_reason` on the single resumable state, `interrupted`.
TICKET_TYPES = ["epic", "story", "task", "bug"]
#: A bug's own optional fields (ADR-0138), valid on a `bug` ticket only. Its
#: severity is how bad the defect is, kept apart from `priority` (how soon).
BUG_FIELDS = ("severity", "reproduction", "expected", "actual", "environment")
BUG_SEVERITIES = ("critical", "high", "medium", "low")
TICKET_STATUSES = ["open", "in_progress", "in_review", "done"]
PRIORITIES = ["critical", "high", "medium", "low"]

#: The titles of the delivery tickets the product skills minted BEFORE
#: ADR-0127. Nothing mints one now; only those older tickets carry them, and
#: the tracker sync and record-external still recognise them by title.
PRODUCT_TICKET_TITLES = {
    "create-prd": "Product definition (PRD)",
    "create-architecture": "Product architecture doc set",
}

# Delivery-ticket predicate: the skills that mint their own delivery ticket and
# ship it as a docs-only PR. EMPTY since ADR-0127: only /acs:create-pr branches,
# commits and opens a PR, so create-prd and create-architecture leave their
# documents uncommitted and run ticketless (STANDALONE_RUN_SKILLS below);
# /acs:create-pr commits them, given a prompt or a ticket id like every skill.
# The name stays, empty, because its callers ask "does this skill own a
# delivery ticket" and the answer is now "none does".
DELIVERY_TICKET_SKILLS = []
DELIVERY_TICKET_TITLES = {}
# The skills whose delivery tickets, minted BEFORE ADR-0127, recorded their own
# PR. Read-only: nothing records one any more, but a delivery ticket still in
# review when acs was upgraded is still mergeable by its id (`gates`), and
# still derives `in_review` (`artifacts`).
LEGACY_DELIVERY_TICKET_SKILLS = ["create-prd", "create-architecture"]

# The skills that run ticketless, in a run of their own (ADR-0122/0123/0127):
# `step start` opens (or resumes) a run over the invocation, and the post-hook
# concludes it. The Audit skills, and the product skills since ADR-0127.
STANDALONE_RUN_SKILLS = AUDIT_SKILLS + PRODUCT_SKILLS

"""The six plan headings create-impl-plan/SKILL.md requires on every run."""
"""The five spec-authoring-fold sections, in the order structure_lint's
--ordered lint checks them (code/SKILL.md's fold contract)."""
"""The two mandatory verbatim clauses the fold requires (code/SKILL.md:398-401)."""


TICKET_ID_RE = re.compile(r"\b([A-Z][A-Z0-9]*-\d+)\b")


class GateError(Exception):
    """Raised when a pre-hook gate fails; message is user-facing (stderr, exit 2)."""


class WorkflowError(GateError):
    """A workflow file outside its contract, or a walk that cannot proceed.
    `line`/`path` locate a file problem; `payload` is the JSON a CLI emits
    before exiting 2 (the epic refusal)."""

    def __init__(self, reason, path=None, line=None, payload=None):
        self.reason = reason
        self.path = path
        self.line = line
        self.payload = payload
        super().__init__(self.render())

    def render(self):
        where = self.path or ""
        if self.line:
            where = "%s:%d" % (where, self.line) if where else "line %d" % self.line
        return "%s: %s" % (where, self.reason) if where else self.reason


class ReconciliationRequired(GateError):
    """Raised by allocate_ticket_id when a (repo_id, prefix) partition has never
    allocated an id; carries the ranked local-evidence proposal for the caller
    to render as actionable stderr."""

    def __init__(self, prefix, repo_id, observed_max, seed_source, proposed_next):
        self.prefix = prefix
        self.repo_id = repo_id
        self.observed_max = observed_max
        self.seed_source = seed_source
        self.proposed_next = proposed_next
        super().__init__(self.render("--seed-next <n>"))

    def render(self, seed_command):
        """Pure: the three-part actionable stderr (blocked+why / local evidence
        as a FLOOR / the exact recovery command); seed_command is the caller's
        own command string so each CLI prints something a user can paste."""
        lines = [
            "blocked — workspace partition %s has never allocated a ticket id and "
            "carries no reconciliation marker, so allocating would restart the %s "
            "sequence at 1 and may collide with ids already used in this repo's "
            "history." % (self.repo_id, self.prefix)
        ]
        if self.observed_max is not None:
            lines.append(
                "Local evidence suggests the highest existing id is %s-%d (source: %s). "
                "Local evidence is a FLOOR, not the truth — the tracker may hold higher ids."
                % (self.prefix, self.observed_max, self.seed_source)
            )
        else:
            lines.append(
                "No local evidence found for the %s sequence." % self.prefix
            )
        lines.append("Confirm the first id to mint:  %s" % seed_command)
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------

def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


#: An ISO-8601 *instant*: a date AND a time, optional fractional seconds,
#: optional `Z` or numeric offset. A bare date does not match, deliberately --
#: see parse_iso. The `T` separator is required; a space-separated or basic
#: ("20260620T090000Z") form is not an instant acs or Claude Code ever writes.
_ISO_INSTANT = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})"
    r"T(?P<time>\d{2}:\d{2}:\d{2})"
    r"(?:\.(?P<frac>\d+))?"
    r"(?P<tz>Z|[+-]\d{2}:?\d{2})?$"
)


def parse_iso(value):
    """Parse an ISO-8601 instant as an aware UTC datetime, else None.

    acs writes the strict `%Y-%m-%dT%H:%M:%SZ` form, but a timestamp it reads
    back may have been written by something else -- another tool or a hand
    edit -- where fractional seconds and explicit offsets both occur. Rejecting
    those would silently read a real instant as "no data".

    Two invariants bound that tolerance:

    * A bare date returns None. ADR 0020 requires it: a caller reads None as
      "no data" and degrades, where a date parsed as midnight would pass for a
      real instant.
    * Acceptance does not vary by interpreter. `datetime.fromisoformat` gained
      most of this leniency in CPython 3.11, so leaning on it would accept
      records on 3.12 that are silently dropped on 3.9 -- this repo's support
      floor, and the exact failure this function exists to prevent. The regex
      and strptime below behave identically on both.

    A value with no timezone is read as UTC; an explicit offset is normalised
    to UTC.
    """
    if not isinstance(value, str):
        return None
    match = _ISO_INSTANT.match(value.strip())
    if not match:
        return None
    # strptime's %f accepts 1-6 digits: pad a shorter fraction, truncate a
    # longer one (sub-microsecond precision is below anything acs measures).
    frac = (match.group("frac") or "").ljust(6, "0")[:6]
    try:
        parsed = datetime.strptime(
            "%sT%s.%s" % (match.group("date"), match.group("time"), frac),
            "%Y-%m-%dT%H:%M:%S.%f")
    except ValueError:
        return None  # a well-shaped but impossible date, e.g. 2026-02-30
    tz = match.group("tz")
    if not tz or tz == "Z":
        return parsed.replace(tzinfo=timezone.utc)
    digits = tz[1:].replace(":", "")
    offset = timedelta(hours=int(digits[:2]), minutes=int(digits[2:]))
    if tz[0] == "-":
        offset = -offset
    return (parsed - offset).replace(tzinfo=timezone.utc)


def slugify(text, max_len=40):
    slug = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return slug[:max_len].rstrip("-") or "change"


def read_json(path):
    """Tolerant read: returns None when the file is missing or corrupt (reported, never raises)."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return None
    except (json.JSONDecodeError, OSError) as exc:
        sys.stderr.write("acs: warning: unreadable/corrupt JSON at %s (%s) — treated as absent\n" % (path, exc))
        return None


#: The in-repo state root's own path segments: <main-checkout>/.acs/state-machine.
STATE_ROOT_SEGMENTS = (".acs", "state-machine")


def _ensure_state_root_ignored(path):
    """Give the state root a `.gitignore` of `*` before the first write under it.

    A repo may run acs without /acs:setup ever adding the root `.gitignore`
    entry (ADR-0105), and the workspace must still never show up as untracked
    files. A `*` rule inside the folder ignores the folder and itself. Only a
    write creates it: a hook that merely looks for state writes nothing, so a
    repo that never runs acs gets no folder."""
    parts = os.path.normpath(os.path.abspath(path)).split(os.sep)
    for i in range(len(parts) - 1):
        if tuple(parts[i:i + 2]) == STATE_ROOT_SEGMENTS:
            root = os.sep.join(parts[:i + 2]) or os.sep
            ignore = os.path.join(root, ".gitignore")
            if not os.path.exists(ignore):
                os.makedirs(root, exist_ok=True)
                with open(ignore, "w", encoding="utf-8") as fh:
                    fh.write("*\n")
            return


def write_json(path, data):
    """Atomic, pretty-printed write (the workspace doubles as a human-readable audit trail)."""
    _ensure_state_root_ignored(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".acs-tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def write_text(path, text):
    """Atomic text write, for the same reason write_json is atomic.

    A bare `open(path, "w")` truncates first, so a crash or a hook timeout
    mid-write leaves a file that is neither the old content nor the new one.
    That matters most for the artifacts written precisely so something survives
    a failure -- `handoff-context.md` is written because compaction is about to
    destroy the conversation, and truncating it is the one outcome worse than
    not writing it at all."""
    _ensure_state_root_ignored(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".acs-tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def deep_merge(base, override):
    """Recursive per-key merge; override wins on leaves."""
    out = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def _git(args, cwd):
    try:
        proc = subprocess.run(
            ["git"] + args, cwd=cwd, capture_output=True, text=True, timeout=10
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def plugin_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


# ---------------------------------------------------------------------------
# Hook chatter
# ---------------------------------------------------------------------------
#
# Shared by lifecycle and filemap (MAR-572 split them apart); they live here
# rather than in either one so neither has to import the other for a logger.

def _warn(message):
    sys.stderr.write("acs: %s\n" % message)


def _note(message):
    """Progress chatter, only under $ACS_DEBUG — a hook that prints on every
    subagent turn is noise in the transcript."""
    if os.environ.get("ACS_DEBUG"):
        sys.stderr.write("acs: %s\n" % message)
