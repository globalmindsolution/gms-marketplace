---
type: regex
target: { source: file, path: docs/product/brainstorms/groomer-bookings.md }
pattern: '^# Brainstorm — groomer bookings\n[\s\S]*\n- \*\*solutions-2\*\* Grooming subscription box — monthly shampoo and treats by post _\(solutions\)_\n[\s\S]*\n- Priority: Must \(proposed\)\n(?![\s\S])'
---

Nobody edits a brief -- it is `/acs:brainstorm`'s (ADR-0152): it still opens
with its title (no front matter was added), still holds the unpicked idea word
for word, and still ends with the last hand-off line, its `(proposed)` marker
intact.
