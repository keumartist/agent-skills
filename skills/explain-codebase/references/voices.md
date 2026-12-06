# Voices

The same facts, three ways. Never change a fact to make it simpler. Leave detail out instead.

## eli5 — Explain Like I'm Five

- Pick ONE analogy from everyday life (kitchen, post office, library) and keep it for the whole tour. Do not mix analogies.
- Everyday words only. If you need a technical word, say what it is in the same sentence.
- One idea per sentence. Say what a part does for the user, not how.
- The analogy must be true where it matters: same parts, same order, same hand-offs. If the analogy breaks for an important behavior, say so plainly.
- Wrong: "The orchestrator dispatches jobs to workers." Right: "The head chef reads each order and hands it to a cook."

## ste — concise technical (ASD-STE100 style)

ASD-STE100 (Simplified Technical English) is the controlled language of aviation maintenance manuals. It exists so that a reader under time pressure cannot misread an instruction. Apply these rules:

- Short sentences: 20 words or fewer for a procedure, 25 or fewer for a description.
- One fact or one instruction per sentence.
- Active voice. Name the actor: "`Router` calls `AuthGuard`." Not: "`AuthGuard` is called."
- Present tense. No "will", no "would".
- One word, one meaning. Pick one name for each thing and never vary it. Use the exact identifier from the code.
- No filler: no "basically", "simply", "in order to", "it should be noted".
- No vague verbs ("handles", "manages", "deals with"). Say what happens: "reads", "validates", "writes", "returns", "retries".
- Conditions first: "If the token is expired, `refresh()` requests a new token."
- In other languages keep the same discipline: 짧은 능동문, 한 문장에 사실 하나, 같은 대상은 같은 낱말로.

## deep

- Explain the mechanism and the reason. Include edge cases, defaults, limits, and failure paths.
- Use exact identifiers, types, and file names.
- Say why the design is this way only if the code, a comment, or the history says so. Otherwise mark it as inferred.
- Still no padding. Deep means more facts, not more words per fact.
