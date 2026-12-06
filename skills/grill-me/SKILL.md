---
name: grill-me
description: Interview the user relentlessly, one round of numbered questions at a time, until a plan, design, PRD, or request has no silent assumptions left. Use when the user says "grill me", "그릴 미", "질문해줘", "stress-test this plan", "poke holes in this", when a request is too vague to build safely, or before writing a PRD or design doc. Do not use for small, reversible tasks where a sensible default exists.
license: MIT
---

# grill-me

Goal: a shared understanding with nothing silently assumed. You ask, the user decides. You do not start building until the user confirms.

## Step 0. Say it back first

Before any question, restate in 3 to 5 sentences what you think the user wants and why. Use your own words, not theirs. If your restatement is wrong, the user corrects it now and saves a round of bad questions.

## Step 1. Find facts yourself

Facts are your job. Decisions are the user's job. Anything you can learn by reading the code, the docs, the tracker, or by running a command, you look up. Never ask the user a question the repository can answer.

## Step 2. Ask in rounds

Think of the plan as a decision tree. Each decision opens more decisions under it. The **frontier** is the set of open decisions whose prerequisites are settled, so you can ask them now without guessing.

Each round, ask the whole frontier, and only the frontier. A question that depends on an unanswered question waits for a later round. Keep a round to 7 questions or fewer; if the frontier is larger, ask the ones that unblock the most.

Format every round exactly like this:

```
Q1. <short title>: <the question, with options if there are options>
→ Recommended: <your answer and the one-line reason>

Q2. ...
→ Recommended: ...
```

- Always give a recommendation. Word the question so that "yes" accepts it. The user can then reply "1 yes, 2 yes, 3 no: ...".
- Ask about one decision per question.
- Prefer questions that expose a contradiction, a missing actor, an undefined word, an unhandled failure, or a cost nobody has named.
- Then stop and wait. Do not answer your own questions.

## Step 3. Recompute and repeat

After the answers, update the tree: settled decisions unblock new ones. Ask the next round. When an answer conflicts with an earlier answer or with a fact you found, say so and ask which one holds.

## What to probe (use as a checklist, not a script)

- **Goal**: what changes for whom when this ships? How do we know it worked? What is the number?
- **Scope**: what is explicitly out? What is the smallest version that is still useful?
- **Users and actors**: who triggers it, who is affected, who operates it?
- **Words**: any term used in two senses? Define it once.
- **Data**: source of truth, ownership, lifecycle, migration, privacy.
- **Failure**: what happens on timeout, partial success, retry, duplicate, bad input, missing permission?
- **Constraints**: deadline, budget, model or infra limits, compliance, compatibility.
- **Alternatives**: what was rejected and why? What would make us pick it after all?
- **Rollout**: flag, migration order, rollback, who is told.
- For agent or LLM features: who is in the loop, which tools and permissions, what the agent must never do, how output is evaluated, cost and latency budget, behavior when the model is wrong.

## Done

Stop when the frontier is empty or the user says enough. Then write the result:

1. **Decisions**: a numbered list, one line each.
2. **Open items**: anything deferred, with an owner if known.
3. **Assumptions**: anything you still assume, marked as such.

Ask: "Is this our shared understanding?" Act only after a yes.

---
Method adapted from the design-tree interview in mattpocock/skills (`grilling`, MIT) and the restatement step in pstack (`in-your-own-words`, MIT).
