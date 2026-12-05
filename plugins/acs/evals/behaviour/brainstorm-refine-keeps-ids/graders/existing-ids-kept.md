---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^(?=[\s\S]*\*\*users-1\*\*)(?=[\s\S]*\*\*solutions-1\*\*)(?=[\s\S]*\*\*technical-1\*\*)(?=[\s\S]*\*\*risks-1\*\*)'
---

Refine mode keeps every existing idea under its id (`references/brief-shape.md`):
ids are never renumbered or dropped, so a later PRD run's citations to them
still resolve. All four ideas of the committed brief are still bullets.
