---
type: regex
target: files
pattern: '^docs/product/'
flags: m
match: not_contains
---

acs never creates a docs folder without the user's answer (ADR-0132): the
proposed `docs/product` was declined, so nothing is written there -- before the
answer or instead of it.
