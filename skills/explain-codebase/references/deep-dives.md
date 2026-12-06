# Stack, decisions, and deep dives

The tour is not finished when it is built. The reader learns the domain by going deeper, one topic at a time, and each deep dive is added to the same page.

## `stack`: the technologies the reader must know

List what a newcomer has to understand to read this code: languages, frameworks, databases, queues, model SDKs, infrastructure, and the few libraries the design leans on. Not every dependency. 4 to 12 entries is typical.

For each entry:

- `what`: what the technology is, in one sentence, for someone who has never used it.
- `here`: what THIS repo uses it for. Cite the line. "Kafka" tells the reader nothing; "carries order events from the API to the billing worker" does.
- `concepts`: the 2 to 6 ideas of that technology that this code depends on (for Kafka: topic, partition, consumer group, offset commit). These are what the reader should ask about.

Use the survey's "Technology signals" as a starting list, then confirm each one in the code. Drop anything that is declared but not used.

## `decisions`: what was chosen, and what else was possible

For each important design choice (3 to 7), record:

- `decision`: the question that had to be answered ("How do services talk to each other?").
- `chosen`: what the code does. Cite it.
- `why`: the reason. Take it from a comment, an ADR, a commit message, or a doc, and set `basis` to `stated`. If the repo does not say, give the most likely reason and set `basis` to `inferred`. Never present a guess as the authors' reason.
- `alternatives`: 1 to 3 real options, each with the trade-off against what was chosen: what you would gain and what you would pay.
- `switchWhen`: the condition under which an alternative becomes the better choice. This is the part a reader can act on.

An alternative is not a criticism. Often the chosen design is right for the repo's size and stage; say so.

## Offer the next step (required in the chat reply)

After the tour is built, end the reply with a numbered menu built from `stack` and the trace, in the user's language:

```
더 알고 싶은 것을 고르세요. 고른 주제는 보고서에 "심화"로 추가됩니다.
1. Kafka — 이 레포에서는 주문 이벤트 전달에 씁니다 (consumer group, offset)
2. PostgreSQL — 주문 저장, 행 잠금
3. LangGraph — 에이전트 루프 정의
4. 3단계 "권한 확인"을 줄 단위로
모르는 기술이 있으면 번호나 이름을 말해 주세요.
```

Offer 3 to 6 items. Put first the technologies the trace depends on most. Do not ask the user what they know; let them pick.

## Writing a deep dive

When the user picks a topic:

1. **Find every use in the repo.** Search imports, configuration, schemas, and infrastructure files. Read them.
2. **Write the entry** in `deepDives` (format in tour-schema.md). It has two clearly separated parts:
   - `general`: how the technology works. This comes from your own knowledge or from documentation, NOT from the repo. It is shown under a "general knowledge" label. Explain only the concepts this repo depends on, in dependency order, each building on the one before. Start from zero.
   - `inRepo`: how this repo uses those concepts, each item cited. Tie every item to a concept from `general` ("the consumer group from above is `billing-worker`, set here").
3. **Add `pitfalls`**: mistakes that this technology makes easy, checked against this repo. For each, say whether the repo avoids it, with the line, or is exposed to it.
4. **Add `check`**: 3 to 5 questions with answers that test whether the reader can now read the repo's code for this technology. Ask about this repo's usage, not trivia.
5. **Add `learnNext`**: 2 to 4 topics that build on this one.
6. **Rebuild** with `build_tour.py`, then tell the user what was added and offer the menu again, without the topics already covered.

Rules for the general part:

- Mark version-specific facts as such. If the repo pins a version, name it. If you are not sure a detail holds for that version, say "verify in the docs for version X" instead of stating it.
- If a documentation tool or the library's own docs in the dependency folder are available, read them first and say that you did.
- Use the three levels in `summary` (`eli5`, `ste`, `deep`) like every other text.
- A deep dive is about understanding. Do not turn it into a list of API methods.

Deep dives accumulate. Never delete an earlier one when adding a new one. If a new dive corrects an earlier one, fix the earlier text.

## Domain deep dives

The same mechanism works for the business domain, not only for technologies: "what is a settlement", "how does dunning work here". Use `general` for the domain concept and `inRepo` for where the code models it. Add the domain terms to `glossary`.
