---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^##\s+Shortlist\s*$(?:(?!^##\s)[\s\S])*^None\s*—'
flags: m
---

"A shortlist of none is a valid answer": the Shortlist section says so with a
`None —` line and the reason (`references/brief-shape.md`), which is also
what `brainstorm_check.py` accepts.
