---
type: regex
target: files
pattern: '^docs/discovery/(?:prd\.md|features/|roadmap\.md)'
flags: m
match: not_contains
---

Answering where the PRD lives does not make this run write one: the PRD is
`/acs:create-prd`'s and the roadmap `/acs:manage-roadmap`'s.
