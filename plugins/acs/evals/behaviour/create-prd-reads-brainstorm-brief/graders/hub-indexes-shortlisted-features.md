---
type: regex
target: { source: file, path: docs/product/prd.md }
pattern: '^###\s+Must\b(?=(?:(?!^###\s)[\s\S])*\]\(features/online-booking/prd\.md\))(?=(?:(?!^###\s)[\s\S])*\]\(features/sms-reminders/prd\.md\))'
flags: m
---

The request never names the brief; the skill finds it under
`docs/product/brainstorms/` on its own (ADR-0152) and carries its two
shortlisted ideas in at the proposed slugs and Must priority -- the hub's Must
group links both feature PRDs.
