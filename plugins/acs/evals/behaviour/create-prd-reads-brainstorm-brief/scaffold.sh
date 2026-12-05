#!/usr/bin/env bash
# A greenfield product with no PRD yet but a committed brainstorm brief
# (ADR-0152): the fixture repo with every line of code, test and build config
# removed, and docs/product/brainstorms/groomer-bookings.md from an earlier
# /acs:brainstorm session. Its shortlist proposes online booking and SMS
# reminders; a subscription box was considered and NOT picked. A local bare
# repository stands in for GitHub.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
. "$here/../_fixtures/repo.sh"
acs_repo
git rm -rq src tests pyproject.toml CHANGELOG.md
cat > README.md <<'MD'
# groomr

Online booking for independent dog groomers. Nothing is built yet.
MD
mkdir -p docs/product/brainstorms
cat > docs/product/brainstorms/groomer-bookings.md <<'MD'
# Brainstorm — groomer bookings

## Problem space

Independent dog groomers lose hours a week to phone and text booking, and
no-shows cost them about a fifth of their slots.

## Ideas

### Booking without phone tag

- **users-1** Online booking — pet owners pick an open slot from a phone _(users)_
- **solutions-1** SMS reminders — a text the day before each appointment _(solutions)_

### Other directions

- **solutions-2** Grooming subscription box — monthly shampoo and treats by post _(solutions)_
- **risks-1** No-show baseline — count no-shows per salon before building _(risks)_

## Shortlist

### users-1 Online booking

- Who: pet owners booking a groomer
- Problem: booking takes phone tag during salon hours
- Value hypothesis: owners book more often when they can book any time
- Riskiest assumption: groomers will publish their open slots
- Cheapest test: a shared booking form for three salons
- Size: M (estimate)

### solutions-1 SMS reminders

- Who: groomers and their customers
- Problem: forgotten appointments become no-shows
- Value hypothesis: a reminder the day before halves no-shows
- Riskiest assumption: owners read SMS more than email
- Cheapest test: send reminders by hand for one salon for two weeks
- Size: S (estimate)

## Open questions

- Does a reminder need a reply-to-cancel option?

## Toward the PRD

Proposals for /acs:create-prd — nothing below is decided until a PRD run
confirms it with the user.

### users-1 Online booking

- Feature slug: online-booking
- Serves: online booking adoption
- Candidate metric: 500 bookings a week across all salons (proposed)
- Priority: Must (proposed)

### solutions-1 SMS reminders

- Feature slug: sms-reminders
- Serves: fewer no-shows
- Candidate metric: no-show rate below 5% of appointments (proposed)
- Priority: Must (proposed)
MD
git add -A && git commit -qm "Start groomr with a brainstorm brief"
acs_local_origin
acs() { python3 "$ACS_SCRIPTS/acs.py" "$@"; }
# The run the skill resumes: a ticketless run (ADR-0127), opened here so its
# id -- and so every grader path -- is deterministic.
acs run new --prompt "Define the groomr product from its brainstorm" > /dev/null
