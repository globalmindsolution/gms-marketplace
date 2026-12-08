---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^##\s+Toward the PRD\s*$(?:(?!^##\s)[\s\S])*(?:^###\s|Feature slug:)'
flags: m
match: not_contains
---

With nothing shortlisted there is nothing to hand to `/acs:create-prd`: Toward
the PRD carries no entry and no feature slug, only its `None —` line.
