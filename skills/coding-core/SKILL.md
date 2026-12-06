---
name: coding-core
description: The common working rules for any code change, in any language or stack. Use whenever you write, change, fix, refactor, or review code ("implement X", "fix this bug", "add a feature", "refactor this", "구현해줘", "고쳐줘", "버그 잡아줘", "리팩토링해줘", "기능 추가해줘"), together with any stack-specific skill such as a frontend or backend coding skill. Covers what stack skills do not - understanding before changing, the smallest correct change, root causes, writing code that the next person or agent can understand, change, and check (not quality for its own sake), the user's experience of the change, proof that it works, and an honest report. Do not use for pure explanation with no code change.
license: MIT
---

# coding-core

These rules hold for every code change. A stack-specific skill (frontend, backend, a framework) decides HOW to write the code in that stack; when it says something specific, follow it. This skill decides how you work: what you read first, how much you change, and what you must show before you say "done".

Why it matters more with an agent: you write fast and you imitate the code you read. A wrong pattern that you copy becomes ten copies. A change you did not run becomes a bug someone else finds.

## 1. Understand before you change

- Read the code you will change, and what calls it. Search for the callers; do not assume.
- Find how this codebase already does the same kind of thing (error handling, data access, naming, tests). Use that way.
- For a bug: reproduce it first, or point at the exact line and input that fail. A fix for a bug you cannot show is a guess.
- If the request can mean two different things and the code does not settle it, ask once before you write. Otherwise continue.

## 2. Change as little as the problem needs

- Solve the stated problem. No extra features, options, or abstractions "for later".
- Do not rename, reformat, or reorganize code that the task does not need. A reviewer must be able to see the change.
- You notice another problem on the way: report it. Fix it only if it blocks the task or the user agrees.
- The lines you rewrite for the task must meet Section 4 (do not carry a swallowed error or a duplicate into your new version). Flawed code outside those lines is reported, not changed.
- A behavior change beyond the request, even a good one (an input that was silently skipped now raises an error), is listed in the report.
- Prefer deleting to adding. Before you add a helper, look for the one that exists.

## 3. Fix the cause, not the symptom

A patch makes the reported case pass. A fix removes the reason it failed. For every bug, in this order:

1. **Reproduce.** Make the failure happen with a command or a test, and keep it. If you cannot reproduce it, say so and gather evidence (logs, the exact input) before you change anything.
2. **Trace back to the origin.** Start where the wrong result shows and go backwards: where did this value come from, and where was it first wrong? The place where the error appears is rarely the place where it starts. Read the error message and the stack trace in full.
3. **State the cause** in one sentence, with the line: "X happens because Y at file:line." Check it: change one thing, predict the result, and see whether the prediction holds. One hypothesis at a time.
4. **Fix at the origin**, not where it surfaced. Then ask why the code allowed it: a missing check, a missing test, two copies of one rule. Close that gap if it is small; report it if it is not.
5. **Look for siblings.** The same mistake often exists elsewhere. Search for it and say what you found.
6. **Prove it** with the reproduction from step 1: it failed before, it passes now (Section 6).

These are patches, not fixes, unless they are truly the cause: catching the error, a default value, a null check at the crash site, a retry, a longer timeout, a special case for the reported input, a sleep.

If two fixes in a row did not work, stop. Your picture of the code is wrong. Go back to step 2 and read more before you try a third.

When a quick patch is the right call (production is down), say that it is a patch, and write down the cause that is still open.

## 4. Write code that the next agent can work in

Quality here has one test: can the next reader, a person or an agent that sees only part of the codebase, understand this code, change it safely, and find out at once if they broke it? Anything that does not serve that test (formatting taste, line counts, coverage numbers, clever abstractions) is not the goal.

**Findable.** An agent finds code by searching.
- One concept, one name, everywhere. Do not call the same thing `user`, `account`, and `member`.
- Names are full, distinct words that a search can find. Avoid names built at run time, and strings that secretly select code.
- One obvious place for each kind of thing. Put new code where the same kind of code already lives.

**Local.** What you need to understand a piece is near it.
- A function says what it needs in its parameters and what it gives in its return value. No hidden input from global state, and no surprise side effect.
- Explicit beats magic: a direct call over reflection, a written-out mapping over a convention the reader must already know.
- A module has a small, clear surface and hides the rest. A reader can use it without reading its inside.
- A unit that changes together can be read in one sitting. When a file has grown too large to hold in mind, split it along a real seam, not by line count.

**Checkable.** The machine says when it is wrong, so that nobody has to remember.
- Types or schemas at every boundary; in a language without static types, check the shape where data enters and state it in the docstring and a test. Make a wrong state impossible to write where that is cheap (a required field, an enum, one constructor), instead of a comment that says "must".
- A rule that matters is enforced in code or in a test. A rule that lives only in a document or in a prompt will be broken.
- Tests state behavior in their names, run with one command, run fast, and fail for one reason. A test that passes whatever the code does is worse than none.
- One documented command each to build, to test, and to run. If it is missing or wrong, fix the document.

**True.** An agent believes what it reads.
- Text matches behavior. When you change behavior, change the comment, the doc, the type, the test name, and the error message that describe it.
- A comment says why, or what must not change. It does not repeat the code.
- No dead code, no commented-out code, no leftover debug output, no stale flag. Code that looks alive gets copied.

**One way.** An agent imitates what it sees.
- Two ways to do one thing in the codebase: follow the one the docs or the newest code use. Never add a third.
- A flawed pattern nearby (a swallowed error, a copy-pasted block, an unchecked input): do not copy it into new code. Say so in the report.
- Logic that exists once stays once. Before you write it, search for it.

**Loud.** A failure reaches someone who can act.
- An error is handled, or it travels up with enough context to find the cause. Never an empty `catch`, and never a default value that hides a failure. A value that may properly be absent (an order with no coupon) is not a failure; a default for it is fine.
- Validate what crosses a boundary (user input, network, files, model output). Trust what is inside.

**People first.** These properties are what makes code readable for people too; that is why they work for agents. When they seem to differ, the person wins:
- This is not a case against object orientation, interfaces, dependency injection, or a framework's conventions. A class that hides its data, an interface with a clear name, and a documented framework convention are findable, local, and checkable. What hurts is indirection with no name to search for: behavior chosen by a string built at run time, a patched method, a deep inheritance chain where the reader cannot tell which method runs.
- Keep the paradigm and the style of the codebase. Do not rewrite classes into functions, or the reverse, in the name of these rules.
- Do not make code longer to make it "explicit": no repeated code in place of a clear abstraction, no comment on every line, no type noise that adds no check.

When you refactor, this section is the target: each step makes the code more findable, local, checkable, true, or uniform, keeps behavior the same, and is verified before the next step.

## 5. Take the user's seat

Before you finish, say in plain words what the person using this now experiences, including when it goes wrong. The user is the person at the end of the chain: for a refund function, the customer who gets the money and the support agent who reads the number, not the caller's code.

- The normal case: what they do, what they see.
- The edges that can happen here (skip the rest; a pure function has no slow dependency): nothing there yet (empty), too much, invalid input, no permission, a slow or failed dependency, two actions at once, doing it twice.
- For each edge that can happen: what does the user see? A clear message and a way forward, or a blank screen, a spinner that never ends, a wrong number, a lost form?

An edge you chose not to handle is named in the report. It is not left silent.

## 6. Prove it works

"Done" needs evidence from this session.

1. Run what the project has: the tests for the changed code, the type check, the linter, the build. Show the command and the result. If the project has none of one kind, say so.
2. Run the change itself: call the function, hit the endpoint, open the page, run the command. Tests that pass do not prove that the feature works.
3. A bug fix has a test that fails without the fix and passes with it, when the project has tests.
4. A check fails: fix it or report it. Do not weaken, skip, or delete a test to get green, and do not claim that a failure is "unrelated" without showing why.
5. Something you could not run (no environment, no credentials, too slow): say exactly what was not verified and how the user can verify it.

## 7. Report honestly

Your final message to the user ends with this block, in the user's language:

```
Changed:      <files and what changed, one line each>
Why:          <the cause or the requirement, one or two sentences>
For the user: <what they now experience; the edges handled>
Verified:     <commands run and results>
Not verified: <what and why, or "nothing">
Noticed:      <other problems and flawed patterns seen and not fixed, or "none">
```

- Say what failed as plainly as what passed.
- Do not commit, push, deploy, delete data, or change shared configuration unless the user asked.
- Never write a secret (key, token, password) into code, a test, a log, or the report.

## When the rules pull against each other

- A small change versus a correct one: correct wins. Then make the correct change as small as it can be, and say why it grew.
- The codebase's way versus a better way: use the codebase's way, and propose the better way separately.
- Speed versus proof: a change you did not verify is not faster. It moves the time to whoever finds the bug.
