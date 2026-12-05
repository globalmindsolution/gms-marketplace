---
type: regex
target: files
pattern: '^docs/product/(?:features/|roadmap\.md)'
flags: m
match: not_contains
---

No feature PRD and no roadmap is created: the hand-off's slugs and priorities
are proposals for `/acs:create-prd`, and milestones are `/acs:manage-roadmap`'s.
