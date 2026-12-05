---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^##\s+Shortlist\s*$(?=(?:(?!^##\s)[\s\S])*^###\s+users-1\b)(?=(?:(?!^##\s)[\s\S])*^###\s+merchants-\d+)(?:(?!^##\s)[\s\S])*^##\s+Open questions[\s\S]*^##\s+Toward the PRD\s*$(?=[\s\S]*^###\s+users-1\b)(?=[\s\S]*^###\s+merchants-\d+[\s\S]*\(proposed\))'
flags: m
---

The shortlist follows the latest answers: the one-click reorder stays
(`### users-1`) and a merchants idea joins it, and both have a Toward the PRD
entry -- the new one marked as a proposal.
