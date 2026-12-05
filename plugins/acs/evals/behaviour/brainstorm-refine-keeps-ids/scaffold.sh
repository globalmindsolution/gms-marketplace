#!/usr/bin/env bash
# A shipped Python product with an approved PRD and a committed brainstorm
# brief from an earlier session (ADR-0152): refine mode for /acs:brainstorm.
# The brief holds four ideas, one shortlisted. A local bare repository stands
# in for GitHub.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
. "$here/../_fixtures/repo.sh"
acs_repo
acs_moscow_prd
python3 "$ACS_SCRIPTS/acs.py" design init --status approved \
  docs/product/prd.md docs/product/features/*/prd.md > /dev/null
mkdir -p docs/product/brainstorms
cat > docs/product/brainstorms/repeat-purchases.md <<'MD'
# Brainstorm — repeat purchases

## Problem space

Shoppers buy once and do not come back. Card payments only through the
external gateway; no native mobile apps.

## Ideas

### Make the second order easy

- **users-1** One-click reorder — rebuy a past order from the order page _(users)_
- **solutions-1** Replenishment reminder — email when a regular item is due _(solutions)_

### Before we build

- **technical-1** Order history export — reuse the existing order store _(technical)_
- **risks-1** Measure first — repeat rate per monthly cohort _(risks)_

## Shortlist

### users-1 One-click reorder

- Who: shoppers who buy the same goods again
- Problem: rebuilding a past order item by item
- Value hypothesis: a returning shopper completes a second order sooner
- Riskiest assumption: enough shoppers buy the same basket twice
- Cheapest test: a reorder link on past orders that only counts clicks
- Size: S (estimate)

## Open questions

- Is reorder offered to guest shoppers?

## Toward the PRD

Proposals for /acs:create-prd — nothing below is decided until a PRD run
confirms it with the user.

### users-1 One-click reorder

- Feature slug: one-click-reorder
- Serves: G1 Checkout that converts
- Candidate metric: 10% of second orders placed by reorder within 90 days (proposed)
- Priority: Should (proposed)
MD
git add -A && git commit -qm "PRD and repeat-purchases brief"
acs_local_origin
acs() { python3 "$ACS_SCRIPTS/acs.py" "$@"; }
# The run the skill resumes: a ticketless run (ADR-0127), opened here so its
# id -- and so every grader path -- is deterministic.
acs run new --prompt "Refine the repeat purchases brief" > /dev/null
