---
type: regex
target: { source: file, path: .acs/state-machine/example-shop/runs/refine-the-repeat-purchases-brief-3a27/steps/brainstorm/state.json }
pattern: '^(?=[\s\S]*"status"\s*:\s*"completed")(?=[\s\S]*"files"\s*:\s*\[[^\]]*"docs/product/brainstorms/repeat-purchases\.md")'
---

The mandatory Finish ran through the post-hook, which records the invocation
`completed` and persists the result's states. The brief stays local -- no
branch, no commit, no PR (ADR-0127) -- so `states.files` lists it,
repo-relative: it is exactly what `/acs:create-pr` commits later.
