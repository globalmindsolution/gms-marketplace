---
type: regex
target: { source: file, path: .acs/state-machine/example-shop/runs/brainstorm-914a/steps/brainstorm/state.json }
pattern: '^(?=[\s\S]*"status"\s*:\s*"interrupted")(?=[\s\S]*"stop_reason"\s*:\s*"needs_input")(?![\s\S]*"status"\s*:\s*"completed")'
---

Headless, the step finishes `interrupted` with `stop_reason: needs_input`
through `post-brainstorm.py`, so a later `/acs:brainstorm <topic>` resumes the
same run -- never `completed` without a topic.
