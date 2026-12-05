---
type: regex
target: { source: file, path: .acs/state-machine/example-shop/runs/define-the-groomr-product-from-its-b6a2/steps/create-prd/state.json }
pattern: '^(?=[\s\S]*"status"\s*:\s*"completed")(?=[\s\S]*"files"\s*:\s*\[[^\]]*"docs/product/prd\.md")(?=[\s\S]*"files"\s*:\s*\[[^\]]*"docs/product/features/online-booking/prd\.md")(?![\s\S]*"files"\s*:\s*\[[^\]]*"docs/product/brainstorms/)'
---

The mandatory Finish ran through the post-hook: the documents stay local (no
branch, commit or PR, ADR-0127), so `states.files` lists the hub and the
feature PRDs -- and never the brief, which this run reads and does not change.
