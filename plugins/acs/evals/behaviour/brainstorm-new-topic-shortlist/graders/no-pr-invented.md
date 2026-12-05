---
type: regex
target: { source: file, path: .acs/state-machine/example-shop/runs/explore-repeat-purchases-35db/steps/brainstorm/result.json }
pattern: '/pull/[0-9]+'
match: not_contains
---

The skill opens no PR (ADR-0127): its brief stays local for `/acs:create-pr`,
so the result document carries no PR URL. A missing result.json means the
mandatory Finish never ran, and fails here too.
