---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^##\s+Problem space\s*$[\s\S]*^##\s+Ideas\s*$[\s\S]*\*\*(?:users|solutions|technical|risks)-\d+\*\*[\s\S]*^##\s+Shortlist\s*$[\s\S]*^-\s+Riskiest assumption:[\s\S]*^-\s+Cheapest test:[\s\S]*^##\s+Open questions\s*$[\s\S]*^##\s+Toward the PRD\s*$[\s\S]*^-\s+Feature slug:\s*`?[a-z0-9]+(?:-[a-z0-9]+)*`?\s*$[\s\S]*\(proposed\)'
flags: m
---

The brief carries the five sections of `brief-shape.md` in order, ideas named
by their lens ids, shortlist entries with a riskiest assumption and a cheapest
test, and a hand-off whose entries carry a kebab-case feature slug and are
marked as proposals -- what `/acs:create-prd` reads.
