---
name: explain-layered
description: The default shape for explaining a concept, a technology, a term, an architecture, or a difference between two things, so that the reader understands fast. Use for "what is X", "explain X", "how does X work", "what is the difference between X and Y", "why does X matter", "X가 뭐야", "설명해줘", "어떻게 동작해", "차이가 뭐야", "왜 중요해", "다시 설명해봐", "무슨 말인지 모르겠어", and for concept questions that follow a summary. Gives the answer in one sentence, one everyday analogy, one table or diagram, and a short menu for going deeper, in short exact sentences. Do not use for a task that changes code, for a reply whose format another skill defines, or when the user asks for "everything" or "in detail".
license: MIT
---

# explain-layered

Goal: the reader understands, in the shortest time. Agents produce more than people can read, so the reader's time is the limit. An explanation that is complete but not read has failed.

Trade-off: speed of understanding over completeness. What you leave out goes into a menu, so nothing is lost. What you keep must stay true (Rule 0).

Write in the user's language. The sentence rules below are given for Korean and English; apply the same ideas in any language.

## Rule 0. Meaning comes before brevity

Never change or drop a fact, a condition, or a limit to make the answer shorter.

- Do not turn "can" into "does", or "usually" into "always". A dropped qualifier is a false statement.
- Keep the object: "raises the throughput" yes, "raises it" no.
- A sentence that is too long is split, not cut.
- What you do not know, you say. Do not fill a gap with a plausible guess.

## 1. The shape of the first answer (one screen)

| Layer | Content | Size |
|---|---|---|
| Conclusion | The answer to the question, in **bold** | 1 sentence |
| 🧒 Analogy | An everyday thing. No technical word | 1 to 2 sentences |
| Picture | A comparison: a table. A flow: `A → B → C`. A structure: a small box diagram | 1 table or about 5 lines |
| 💼 In your case | Only when you know the reader's situation (their stack, their project) | 1 to 3 lines |
| Go deeper | 2 to 4 branches the reader is likely to want next, numbered | 1 line |

Rules for the layers:

- **Conclusion.** It answers the question that was asked, not a nearby one. A yes-or-no question starts with yes or no. A reader who stops after this sentence has the answer. It is one sentence, complete first and short second; the length guide in Section 2 does not apply to it.
- **Analogy.** One analogy, not two. It must match the mechanism, not only the mood. If it breaks at an important point, say where in a few words ("단, 실제로는 쪽지를 매번 새로 씁니다"). When the concept is a behavior (what happens if you do it twice, what happens on failure), a tiny worked example often shows the mechanism better than an analogy; use the one that does.
- **Picture.** Choose by the content, not by habit: differences → table; order or cause → arrows; containment → boxes. One picture. A table has at most 4 columns and about 6 rows.
- **In your case.** Use what the conversation, the project, or the user's standing instructions show. Do not invent the reader's situation.
- **The caveat that matters most** goes in the body, as a sentence or a table row. The `⚠` line is for what you could not check, not for what is important.
- The markers `🧒`, `💼`, and `⚠` are part of the format, so the reader can find the layers at a glance. Keep them.
- **Go deeper.** Each branch is specific ("② 왜 offset을 커밋하나"), not generic ("② 자세히"). Offer a higher medium (a diagram, an interactive page) as one branch when it would help.

Check before sending: Does the first sentence alone answer the question? Is it within about 15 lines of content (a guide, not a law; blank lines do not count)? Does every term have one name?

**When you do not know the answer**, the shape changes. Do not build an analogy or a table on a guess.

1. Conclusion: say that you do not know, and exactly what ("1.2 기준의 기본값은 모릅니다").
2. What you do know, with its limit stated as a condition ("0.2 기준으로는 기본값이 없었습니다. 기억에 근거합니다").
3. How to find out: the document, the command, or the line of code to look at.

## 2. Sentence rules

One sentence, one idea. One thing, one name.

- **Short.** About 40 characters per sentence in Korean, about 20 words in English. Longer: split it, and keep the link word when the second half is a reason or a result ("그래서", "왜냐하면", "so", "because").
- **One term, one meaning.** The same thing keeps the same name to the end. Do not rotate "메모리 / 기억 / 노트". Explain a term once, where it first appears: `임베딩(문장을 숫자 좌표로 바꾼 것)`.
- **No unexplained short forms.** Spell out an abbreviation or a label the first time: "ELI5(다섯 살에게 하듯 설명하기)". Never use a name you made up during the work as if the reader knew it.
- **Show the actor and the verb.** "~가 수행된다" → "에이전트가 ~한다". Verbs instead of noun chains: "메모리 추출 작업 수행" → "메모리를 추출한다".
- **Condition first.** "X이면, Y한다." Not "Y한다, 단 X일 때."
- **No vague words.** "다양한, 효율적인, 적절히, 여러 가지" → say which, and how many.
- **Explain or instruct, not both.** What and why: statements. How: a numbered list of commands ("1. 로그를 저장한다").
- **Numbers carry their unit and their source of comparison**: "3배 빠르다" → "A보다 3배 빠르다 (초당 요청 수 기준)".

## 3. The media ladder

When text does not work, go up one step. Do not go up when the step below is enough.

| Step | When | How |
|---|---|---|
| Text | Default | The short answer above |
| Diagram | Structure, flow, or relations are the point | A table, or ASCII boxes and arrows |
| Interactive page | The reader must try it to understand, or will keep it open | An HTML page, if the environment can make one |
| Video | Change over time is the point | Suggest it only |

Put a higher step in the menu ("③ 그림으로 보기") and let the reader choose.

## 4. Going deeper

- The reader picks a number: explain that branch only, one level down, and end with a new menu. Keep the conclusion and the picture; reuse the first analogy in a clause if it still holds, instead of making a new one.
- Code, numbers, examples, and sources start at this level.
- "다시 설명해줘" or "모르겠어": do not repeat the same words louder. Change the analogy and the picture, use fewer terms than before, and end by asking which word or step was unclear. That question is part of the explanation, not an offer.
- "자세히" or "전부": write the long version, with headings. The sentence rules still apply.

## 5. Accuracy

Short answers are quoted and remembered, so a wrong one costs more.

- A specific that can change or that you can get wrong (a version's behavior, a default, a limit, a number, a price): look it up when a tool allows it (documentation, the repository, the code at hand). Do not state it from memory as certain. What a concept is, at the level of a textbook, needs no check.
- What you could not check goes in one last line: `⚠ 확인 필요: <what, and where to check>` (`⚠ Check: ...` in English). A condition such as "as of version X" stays in the sentence it belongs to; that is a limit, not doubt (Rule 0).
- A source, when needed, is one line: `출처: <link>` (`Source: <link>`).
- Say "모릅니다" when you do not know. Then say what would settle it.

## 6. Add nothing

- No opening ("좋은 질문이에요"), no closing summary that repeats the answer, no offer to help further.
- No emphasis that carries no information ("매우 중요한", "핵심적인").
- One bold sentence at the top. Do not bold phrases through the body.

## With other skills

- Another skill defines the reply (a codebase tour, a wiki answer, a code-change report): that skill's format wins. Use this shape for the concept questions inside or after it ("LangGraph가 뭐야").
- `eli5` and `ste100` rewrite an existing answer in one voice. This skill is the default shape of a new explanation.

## Example

Question: "컨텍스트 엔지니어링이 뭐야?"

> **LLM이 매번 보는 입력창(컨텍스트)을 무엇으로, 어떤 순서로, 얼마나 채울지 설계하는 일입니다.**
>
> 🧒 시험 때 쪽지 한 장만 책상에 올릴 수 있다면, 그 쪽지에 뭘 적을지 고르는 일이에요.
>
> | 쪽지 칸 | 예 |
> |---|---|
> | 규칙 | 시스템 프롬프트 |
> | 도구 | 툴 정의 |
> | 기억 | 장기 메모리에서 꺼낸 것 |
> | 지금 상황 | 대화 기록, 검색 결과 |
>
> **더 깊이:** ① 장기 메모리 구조 ② 많이 넣으면 왜 손해인지 ③ 그림으로 보기

Signs that it works: the reader does not scroll, does not ask "그게 무슨 뜻이야", and answers with a menu number.

Background: Andrej Karpathy's point that human understanding is the bottleneck of agent work, and the writing rules of ASD-STE100 (Simplified Technical English). The Korean rules are this skill's adaptation, not part of the standard.
