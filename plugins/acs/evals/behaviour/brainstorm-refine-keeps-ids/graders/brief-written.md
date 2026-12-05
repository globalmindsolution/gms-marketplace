---
type: regex
target: { source: file, path: docs/product/brainstorms/repeat-purchases.md }
pattern: '^#\s+Brainstorm\b'
flags: m
---

Refine mode edits the existing brief in place (ADR-0152); it is still there
under its name, with its title. (A `file_exists` grader would not do: it sees
only files a run creates, and this one was committed by the scaffold.)
