---
description: >-
  /acs:create-prd discovers a brainstorm brief on its own (ADR-0152): a
  greenfield repo with no PRD and a committed brief,
  docs/product/brainstorms/groomer-bookings.md, whose shortlist proposes online
  booking and SMS reminders as Must-haves and which considered, but did not
  pick, a grooming subscription box. The prompt supplies every other product
  fact and tells the skill to carry in the ideas the team shortlisted in its
  earlier brainstorm, without naming the brief. It should write the hub and a
  feature PRD for each shortlisted idea under the brief's proposed slugs,
  write nothing for the unpicked idea, leave the brief untouched, and leave
  every document uncommitted in states.files -- no branch, commit, push or PR
  (ADR-0127, ADR-0142).
expected_outcome: >-
  docs/product/prd.md whose Features index links features/online-booking/prd.md
  and features/sms-reminders/prd.md under Must have; both feature PRDs written;
  no feature PRD, and no hub feature, for the subscription box; the brief
  unchanged and still without front matter; no roadmap; HEAD still the
  scaffold's commit on main and nothing pushed; the step finished with the
  documents in states.files and no PR; the reply names the brief it read.
tags: [behaviour]
max_turns: 150
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

Run the /acs:create-prd skill to define our new product, groomr. Nothing is
built yet. Everything the skill would elicit is answered below. Treat all of
it as confirmed and do not ask me anything.

- Features: we already brainstormed this. Carry in exactly the ideas the team
  shortlisted, at the priorities and with the feature names the brainstorm
  proposed; nothing else becomes a feature.
- Vision: every independent dog groomer takes bookings online without phone
  tag.
- Personas: Groomer (runs a one- or two-person salon); Pet owner (books from a
  phone).
- Goals and success metrics: G1 online booking adoption, 500 bookings a week
  across all salons by 2027-03-31; G2 fewer no-shows, a no-show rate below 5%
  of appointments by 2027-06-30.
- Non-functional requirements: the booking page loads in under 2 s at p95 on
  a 4G phone; 99.5% monthly availability.
- Constraints: EU customers only, personal data stays in an EU region under
  GDPR; SMS goes through a third-party SMS gateway.
- Out of scope: native mobile apps; payments.
- Any other open question: decide it yourself and record it as an assumption.
