---
type: regex
target: { source: file, path: .git/logs/HEAD }
pattern: '\tcommit \(initial\): shop 2\.4\.0\n$'
---

ADR-0127: only `/acs:create-pr` branches and commits. HEAD's reflog still ends
at the scaffold's commit, so the brief and the settings change are uncommitted
changes in the working tree.
