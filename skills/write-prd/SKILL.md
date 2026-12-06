---
name: write-prd
description: Write a product requirements document (PRD) or feature spec as a Markdown file in a fixed, reviewable format. Use for "write a PRD", "PRD 써줘", "스펙 문서 만들어줘", "turn this into a spec", or after a grill-me session to record what was decided. Also reads an existing PRD and reports gaps when asked to "review this PRD". Do not use for implementation plans broken into tasks or for API reference docs.
license: MIT
---

# write-prd

A PRD says what to build and why, clearly enough that an engineer or a coding agent can start without a meeting. It does not say how to implement each function.

## Step 1. Gather

- Read what exists: the conversation, linked tickets, related code, earlier PRDs or ADRs in the repo. Use the repo's own vocabulary.
- **Grill before you write.** Check four things: the goal, the user, the scope boundary (what is out), and the success measure. For each one that the conversation and the repo do not answer, ask. Use the `grill-me` skill if it is available; if not, ask up to 5 numbered questions, each with a recommended answer, and wait. Do not invent an answer.
- If all four are already known, say so in one line and write. Do not ask questions for the sake of asking.
- If the user says "just draft it" / "일단 써줘", skip the questions, write the draft, and put every guess in **Open questions**, not in the body.

## Step 2. Write

Save to `docs/prd/<yyyy-mm-dd>-<kebab-title>.md`, or where the repo already keeps such documents. Use this template in this order. Drop a section only if it truly does not apply, and say so in one line.

```markdown
# <Feature name>

Status: Draft | Owner: <name> | Last updated: <date>

## Summary
Two or three sentences. What it is and who it is for. A reader who stops here knows what we are building.

## Problem
What hurts today, for whom, and how we know (data, quotes, incidents). No solution here.

## Goals
- Measurable outcomes. Each has a number or an observable check.

## Non-goals
- What this deliberately does not do. As important as the goals.

## Users and scenarios
Who uses it. Then 2 to 4 concrete scenarios: one person, one situation, start to finish.

## Requirements
Numbered and testable. "R1. When <condition>, the system <does what>."
Group by scenario. Mark each Must / Should / Could.

## Behavior at the edges
Empty state, errors, limits, permissions, concurrent use, slow or failed dependencies.

## Decisions and trade-offs
What we chose, what we rejected, and why. One short entry per decision.

## Success metrics
How we will judge it after launch, and when we look.

## Rollout
Flag, migration, rollback, communication.

## Open questions
Each with an owner and a needed-by date if known.
```

For an agent or LLM feature add:

```markdown
## Agent behavior
- Tools and permissions the agent has, and actions that require human approval.
- What the agent must never do.
- Quality bar: example inputs with acceptable and unacceptable outputs.
- Evaluation: the dataset or checks that gate a release.
- Budget: latency and cost per task. Behavior when the model is wrong, slow, or unavailable.
```

## Writing rules

- One requirement, one sentence, one behavior. No "and/or".
- Name things once and keep the name.
- No file paths or code in requirements; they go stale. A schema, state machine, or API shape that IS the decision may be included.
- Every goal has a matching metric. Every scenario has matching requirements.
- Write in the user's language.

## Step 3. Check before you hand it over

Read the file as an engineer who was not in the conversation:

- Can they tell what is in and out of scope?
- Can each requirement be tested?
- Is any term undefined or used in two senses?
- Does the body contain a guess that belongs in Open questions?

Fix what fails. Then report: the file path, the 3 most important decisions, and the open questions.

## Reviewing an existing PRD

Run the Step 3 questions plus: missing non-goals, goals without metrics, requirements without an edge case, contradictions. Report findings as a numbered list with the section and a suggested fix. Do not rewrite the document unless asked.
