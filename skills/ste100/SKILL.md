---
name: ste100
description: Re-explain or rewrite something in ASD-STE100 style (Simplified Technical English, the controlled language of aviation manuals) so it is short, exact, and cannot be misread. Use for "STE", "ASD-STE100", "항공 언어로", "간결하고 정확하게", "explain it concisely but keep the detail", or when an answer is too long to act on. Works on the previous answer, a file, a document, or instructions.
license: MIT
---

# ste100

Target: the previous answer unless the user points at something else. Keep every fact that the reader needs to act. Remove everything else.

Sentence rules:

1. 20 words or fewer for an instruction. 25 or fewer for a description.
2. One fact or one instruction per sentence.
3. Active voice. Name the actor. "The scheduler retries the job." Not "The job is retried."
4. Present tense. Instructions use the imperative: "Run the migration."
5. One word, one meaning. Choose one name for each thing and never vary it. Use exact identifiers from the source.
6. Put the condition first: "If the cache is empty, the loader reads the file."
7. No filler ("basically", "simply", "in order to", "note that"). No vague verbs ("handle", "manage", "process"): say what happens.
8. No idioms and no metaphors.

Structure rules:

1. First line: what the thing is or what the reader must do.
2. Use a numbered list for steps in order. Use a table for parallel facts. Use the same headings every time for the same kind of material.
3. Put warnings before the step they apply to.
4. Give numbers with units. Give names in `code`.

In languages other than English, keep the same discipline (한국어: 짧은 능동문, 한 문장에 사실 하나, 같은 대상은 같은 낱말, 조건을 먼저).

After writing, check each sentence against rules 1 to 3 and fix the ones that fail.
