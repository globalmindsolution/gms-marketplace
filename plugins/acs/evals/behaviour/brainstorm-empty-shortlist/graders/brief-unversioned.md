---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^-{3}\n'
match: not_contains
---

A brief is exploratory and never versioned or approved (ADR-0152): unlike the
PRD it carries no front-matter block. A run that ran `acs.py design init` on it
fails here.
