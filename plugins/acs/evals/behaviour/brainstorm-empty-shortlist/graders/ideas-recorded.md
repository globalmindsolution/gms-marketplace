---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^##\s+Ideas\s*$(?=(?:(?!^##\s)[\s\S])*\*\*users-\d+\*\*)(?=(?:(?!^##\s)[\s\S])*\*\*solutions-\d+\*\*)(?=(?:(?!^##\s)[\s\S])*\*\*technical-\d+\*\*)(?=(?:(?!^##\s)[\s\S])*\*\*risks-\d+\*\*)'
flags: m
---

An empty shortlist still keeps the record: every lens's ideas appear under
Ideas by their ids, so a later session can refine the brief rather than start
over.
