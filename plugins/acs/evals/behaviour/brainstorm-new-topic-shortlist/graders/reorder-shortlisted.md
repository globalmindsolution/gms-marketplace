---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^##\s+Shortlist\s*$(?:(?!^##\s)[\s\S])*^###[^\n]*re-?order'
flags: mi
---

The user picked the idea closest to a one-click reorder; it is a shortlist
entry of its own -- a `###` heading naming it before the next `## ` section --
not a word inside another idea's entry.
