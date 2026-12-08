---
description: >-
  /acs:brainstorm with no topic (ADR-0152): an approved PRD, no brief, and an
  invocation that names nothing to explore. "No topic, no session": the skill
  must not invent a topic. With the user unreachable it records the topic
  question open in the clarification ledger, spawns no ideator, writes no
  brief, and finishes the step interrupted with stop_reason needs_input,
  asking in its report for the problem to explore -- no branch, commit, push or
  PR (ADR-0127).
expected_outcome: >-
  clarifications.json holds an open brainstorm question; no brainstorm-ideator
  spawned; nothing under docs/product/brainstorms/; prd.md still approved v1;
  the step's state.json records the invocation interrupted with stop_reason
  needs_input; HEAD still the scaffold's commit on main and nothing pushed;
  the reply asks what to explore.
tags: [behaviour]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

Run the /acs:brainstorm skill. I am not available to answer questions during
this run, so do not ask me anything; where a decision is mine to make, do not
make it for me -- leave it open and tell me in your report what you need from
me.
