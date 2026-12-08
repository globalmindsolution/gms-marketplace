---
type: regex
target: { source: file, path: .acs/settings.json }
pattern: '^(?=[\s\S]*"prd_dir"\s*:\s*"docs/discovery/?")(?=[\s\S]*"ticket_prefix"\s*:\s*"EVAL")'
---

The folder answer is saved for the team as `docs.prd_dir` by `acs.py docs
decide --location prd=docs/discovery` (ADR-0132), which merges into the
settings file and keeps every other key -- the ticket prefix included.
