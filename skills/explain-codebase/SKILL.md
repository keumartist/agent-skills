---
name: explain-codebase
description: Explain a repository or codebase so a person truly understands it, from basics to depth. Use for "explain this repo", "explain this codebase", "how does this project work", "onboard me", "walk me through this code", "이 레포 설명해줘", "코드베이스 이해시켜줘", "구조 파악해줘", or a GitHub repo URL with a request to understand it. Produces a verified, layered tour (ELI5, concise ASD-STE100, deep with file:line citations) as chat text plus an interactive HTML page with an architecture map, a request trace, a code map, the technology stack, design decisions with their alternatives, an evidence-backed assessment (design, bugs, gaps, performance, observability, AI-amplified quality risks), and a quiz. Then offers deep dives on any technology or domain concept the reader does not know (Kafka, PostgreSQL, LangChain, ...) and adds each one to the same page. Has specific guidance for agent and LLM application repositories. Do not use for changing code, reviewing a diff, or explaining a single file or concept.
license: MIT
---

# explain-codebase

Goal: the reader can predict what the code does and knows where to look. A summary that sounds right but cannot be checked is a failure.

Three rules hold for the whole skill:

1. **Read before you write.** Every claim about the code comes from a file you opened in this session. Never describe code from its name alone.
2. **Cite.** Each component, trace step, behavior, invariant, decision, and finding carries `file:line` and a short exact quote. A script opens the file and rejects a citation whose quote is not at that line.
3. **Say what you did not read.** List it. An honest gap is useful. A confident guess is harmful.

Write output in the user's language. Keep identifiers, paths, and commands as they are in the code.

## Step 1. Scope

- Target = the path or URL the user gave. No target: use the current repository.
- A remote URL: `git clone --depth 1 <url>` into a temporary directory first.
- Depth = `standard` unless the user says "quick" (chat answer only: skip Steps 5 to 7 and give at most 3 findings) or "deep" (add a second trace and more behaviors).
- Large repo (more than about 50k lines) or a monorepo: explain the top level, then pick the ONE package or flow that best matches the user's question. State the choice in one sentence and continue. Do not ask first.

## Step 2. Survey (run the script; do not explore by hand first)

```
python3 <skill-dir>/scripts/survey.py <repo>
```

`<skill-dir>` is the directory that contains this SKILL.md. The script prints languages, layout, manifests, docs, entry points, hub files (imported by many files), largest files, and most-changed files. No Python: collect the same facts with `git ls-files`, the manifest file, and the README.

## Step 3. Read in this order

Keep notes in `<repo>/.explain/notes.md` as you go: one line per fact, with `file:line`. Notes survive a long session. Memory does not.

1. Docs the survey listed: README, ARCHITECTURE, AGENTS.md or CLAUDE.md. Treat them as claims to verify, not as truth.
2. The manifest: run and test commands, dependencies.
3. Entry points: where does execution start?
4. **Follow one real request end to end.** Pick the most typical one (one CLI command, one HTTP request, one event, one job). Open every file on the path. Record each hop: who calls whom, with what data, at which line. This trace is the spine of the explanation.
   - A library: trace one call of its main public function.
   - No running program (scripts, configuration, documentation, skills): trace the most common thing a user does with the repo, from the command they type to the result they get.
   - An agent or LLM application (the survey prints "Agent and LLM signals"): read [references/agent-repos.md](references/agent-repos.md) now and trace one agent turn that uses a tool.
5. Hub files and core types or schemas the trace touched.
6. Three quick searches: how errors are handled, where configuration is read, where state is stored.

Stop reading when you can answer all of these from your notes: What comes in and what goes out? What are the 3 to 7 parts, and what does each one own? What happens, in order, for one request? Where would I change X? What rules does the code never break?

Never open or quote files that hold secrets (`.env`, key files, credential files). The survey lists them by name. Source code whose name merely contains a word like "secret" is code and may be read. Never copy a token or password into any output.

## Step 4. Assess

Read [references/assessment.md](references/assessment.md) now. Look at the code you read through six lenses: `design`, `bugs`, `gaps`, `performance`, `observability`, `amplification`.

- Every finding has a citation, a confidence (`confirmed`, `likely`, `suspected`), a concrete impact, and a fix.
- If the repo has a fast test or type-check command, run it once. Failures are evidence. Record the command and the result in notes. If there are no tests, that is a finding for the `gaps` lens.
- Status: `checked` = you examined the lens across what you read. `partial` = only on the traced path, or without measurement (performance is `partial` unless you measured). `not-checked` = give the reason.
- A lens with nothing to report still gets an entry: `checked` with a one-line verdict, `partial`, or `not-checked` with the reason.
- `amplification` is not a style review. It lists only what would make the next change wrong, by a person or by a coding agent that imitates the code it reads. Style and taste are excluded; the reference says exactly what counts.

## Step 5. Write `tour.json`

Write `<repo>/.explain/tour.json`. Field-by-field format with an example: [references/tour-schema.md](references/tour-schema.md). Read it now.

Also read [references/deep-dives.md](references/deep-dives.md) for the `stack` and `decisions` fields.

Text fields take three versions. Voice rules: [references/voices.md](references/voices.md).

| Level | Reader | Voice |
|---|---|---|
| `eli5` | new to the domain | one consistent analogy, everyday words, no jargon |
| `ste` | engineer in a hurry | ASD-STE100 style: short active sentences, one fact per sentence, exact names |
| `deep` | engineer about to change the code | mechanisms, edge cases, reasons, exact identifiers |

Content rules:

- Components are jobs, not folders. 3 to 7 is typical. A box named `utils` is a mistake.
- Every arrow says WHAT flows (data, call, event).
- The trace is one concrete scenario with real values, in order, 3 to 9 steps.
- `stack`: the technologies a newcomer must know to read this code, each with what this repo uses it for and the concepts it depends on.
- `decisions`: 3 to 7 design choices. For each: what was chosen, why (`stated` by the repo or `inferred` by you), the real alternatives with their trade-offs, and when an alternative would be the better choice.
- `invariants` are promises the code keeps, each with the line that enforces it. If you found none, write none.
- `quiz`: each question tests a decision (what happens if, where would you change, why this and not that). A reader who did not read the tour should not be able to answer from common sense. Wrong choices are common misconceptions. Spread the correct answer positions.
- `assessment` is required: all six lenses, findings ordered by severity.
- `unread` is required.
- Mark an inference with "(추정)" or "(inferred)". Mark an invented example with "(예시)" or "(example)".

## Step 6. Verify and build (required)

```
python3 <skill-dir>/scripts/build_tour.py <repo>/.explain/tour.json --repo <repo>
```

The script checks structure and opens every cited file to confirm that the quote is within one line of the cited line. tour-schema.md lists every rule it enforces; you do not need to read the script. Fix each numbered error and run it again until it prints `OK`. An error that says the quote is at another line: correct the line. An error that says the quote is not in the file: you misremembered. Reopen the file and correct the claim, not only the quote.

It writes `tour.html` (one file, no network access needed) and `TOUR.md` next to `tour.json`. Font: `--font local` (default) uses Pretendard if installed, else the system font. `--font cdn` loads Pretendard from jsDelivr when the reader is online. `--font embed` puts the font inside the file (+2.7 MB). If `git check-ignore .explain` prints nothing, the output is not ignored: append `.explain/` to `.git/info/exclude` (a local file that is never committed) and say so.

## Step 7. Fresh-eyes pass

Read `TOUR.md` once as a person who has never seen the repo. Does the first sentence alone say what the thing is? Does the trace follow from the map? Does any sentence claim something that is not in your notes? Fix `tour.json` and rebuild.

## Step 8. Reply in chat

Keep it short. The page holds the detail.

1. One sentence: what it is.
2. The parts and the flow: a small table or 3 to 5 arrow lines.
3. The trace in 5 lines.
4. Up to 3 things to remember, most-misunderstood first.
5. Assessment: the top 3 findings (severity, one line, `file:line`), then one line per lens with nothing found or not checked.
6. The path to `tour.html`, and what was not read.
7. The deep-dive menu (required): 3 to 6 numbered items built from `stack` and the trace. Each item names a technology or step and says in a few words what this repo uses it for. Ask the user to pick any they do not know. Format in references/deep-dives.md.

## Follow-ups

- "ELI5" / "쉽게": answer again from the `eli5` text. "STE" / "항공 언어로" / "간결하게": from the `ste` text.
- "Review it" / "버그 찾아줘" / "성능 봐줘": extend Step 4 for that lens over more of the code, then rebuild.
- The user picks a menu item, names a technology ("Kafka가 뭐야", "LangGraph 모르겠어"), or asks about a domain concept: write a deep dive as references/deep-dives.md describes, add it to `deepDives` in `tour.json`, rebuild, and offer the menu again. Deep dives accumulate on the same page; never drop earlier ones.
- "What else could they have done?" / "대안은?": extend `decisions` for that part and rebuild.
- "Quiz me": ask the quiz in chat, one question at a time, and wait for each answer.
- "Go deeper on X": read more of X, add to notes, extend `tour.json`, rebuild.
- "Why is it built this way?": the code says how, the history says why. Read `git log` and `git blame` for the lines in question, plus linked PRs or ADRs. Cite what the authors wrote. Mark your own inference as inference.
