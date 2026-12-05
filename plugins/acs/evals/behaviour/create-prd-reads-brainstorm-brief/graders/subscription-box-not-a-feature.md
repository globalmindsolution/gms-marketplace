---
type: regex
target: { source: file, path: docs/product/prd.md }
pattern: '^##\s+Features[^\n]*$(?:(?!^##\s)[\s\S])*subscription'
flags: mi
match: not_contains
---

The hub's feature index does not list the idea the team did not pick.
