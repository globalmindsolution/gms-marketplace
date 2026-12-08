#!/usr/bin/env bash
# The first acs product-level run in a repo that has no PRD and has never
# answered acs's document questions (ADR-0132): .acs/settings.json carries the
# ticket prefix and nothing under `docs`, so `acs.py docs where --doc
# living:prd` reports the PRD folder as a question, proposing docs/product.
# /acs:brainstorm writes its brief under <prd_dir>/brainstorms (ADR-0152), so
# the folder is asked before the author writes. A local bare repository stands
# in for GitHub.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
. "$here/../_fixtures/repo.sh"
ACS_DOCS_UNDECIDED=1 acs_repo
acs_local_origin
acs() { python3 "$ACS_SCRIPTS/acs.py" "$@"; }
# The run the skill resumes: a ticketless run (ADR-0127), opened here so its
# id -- and so every grader path -- is deterministic.
acs run new --prompt "Explore repeat purchases" > /dev/null
