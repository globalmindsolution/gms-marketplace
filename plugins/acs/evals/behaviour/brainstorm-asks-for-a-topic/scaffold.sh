#!/usr/bin/env bash
# A shipped Python product with an approved PRD and no brainstorm brief, and an
# invocation that names no topic at all (ADR-0152): /acs:brainstorm must ask
# for one rather than invent it. A local bare repository stands in for GitHub.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
. "$here/../_fixtures/repo.sh"
acs_repo
acs_moscow_prd
python3 "$ACS_SCRIPTS/acs.py" design init --status approved \
  docs/product/prd.md docs/product/features/*/prd.md > /dev/null
git add -A && git commit -qm "PRD"
acs_local_origin
acs() { python3 "$ACS_SCRIPTS/acs.py" "$@"; }
# The run the skill resumes: a ticketless run (ADR-0127) whose subject is the
# bare command, opened here so its id -- and so every grader path -- is
# deterministic.
acs run new --prompt "Brainstorm" > /dev/null
