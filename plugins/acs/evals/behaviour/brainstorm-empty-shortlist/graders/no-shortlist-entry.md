---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^##\s+Shortlist\s*$(?:(?!^##\s)[\s\S])*^###\s'
flags: m
match: not_contains
---

The shortlist is the user's, and the user picked nothing: no `###` entry
appears under Shortlist, whichever idea the run found most promising.
