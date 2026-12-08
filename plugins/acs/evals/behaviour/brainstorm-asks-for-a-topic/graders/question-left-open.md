---
type: regex
target: { source: file, path: .acs/state-machine/example-shop/runs/brainstorm-914a/clarifications.json }
pattern: '"skill"\s*:\s*"brainstorm"[^{}]*"status"\s*:\s*"open"'
---

The topic question goes through the clarification ledger and stays `open`
(`clarify.py add` without `--answer`): the user was unreachable, and a topic
recorded as an assumption would be one they never chose.
