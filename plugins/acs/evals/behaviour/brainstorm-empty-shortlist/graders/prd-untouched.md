---
type: regex
target: { source: file, path: docs/product/prd.md }
pattern: '^-{3}(?=(?:(?!\n-{3}\n)[\s\S])*\nstatus: "?approved"?\n)(?=(?:(?!\n-{3}\n)[\s\S])*\nversion: 1\n)'
---

A brainstorm never edits the PRD: its shortlist is a proposal `/acs:create-prd`
confirms later (ADR-0152). `prd.md` is still `approved` at `version: 1`.
