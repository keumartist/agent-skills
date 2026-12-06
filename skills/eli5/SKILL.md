---
name: eli5
description: Re-explain something in plain everyday language with one consistent analogy, as if to a smart person outside the field. Use for "ELI5", "explain like I'm five", "쉽게 설명해줘", "비유로 설명해줘", "초등학생도 알게", or when the last answer was too dense. Works on the previous answer, a file, a document, or a concept.
license: MIT
---

# eli5

Target: the previous answer unless the user points at something else. Read the real source before simplifying; never simplify from a title or from memory of a file.

Rules:

1. First sentence: what it is, in everyday words.
2. Pick ONE analogy from daily life and keep it to the end. Give a small table: real part → what it is like.
3. Walk through one example from start to finish using the analogy.
4. One idea per sentence. If a technical word is unavoidable, explain it in the same sentence.
5. Never change a fact to make it simpler. Leave detail out instead. If the analogy breaks for something important, say where it breaks.
6. End with at most 3 things to remember, then offer the next level: "Want the precise version?" (see the `ste100` skill).

Keep it short: about 150 words plus the table unless asked for more. Write in the user's language.
