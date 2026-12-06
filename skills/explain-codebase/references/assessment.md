# Assessment: six lenses

Understanding a codebase includes knowing where it is weak. After the trace, look at the code you read through six lenses. Report what you can show, with the line. Report "checked, nothing found" or "not checked" for the rest. Never pad.

## Ground rules

1. **Evidence or silence.** Every finding cites the line that shows it. No citation, no finding.
2. **Say how sure you are.**
   - `confirmed`: you reproduced it (ran a test or command and saw it), or every hop of the failing path is cited.
   - `likely`: the code path is clear, but you did not run it or one hop is unread.
   - `suspected`: a pattern that often goes wrong. You did not trace a failing case.
3. **Say what breaks.** `impact` names the consequence inside the system: wrong data, lost work, cost, an outage. "Hard to maintain" is not an impact.

   **Say what the user experiences.** `userImpact` is required and is written from the seat of the person using the product, as one concrete scene: who they are, what they did, what they see or do not see, and what it costs them. Use no code words. Trace the failure forward to the screen, the response, the message, or the result the user receives; cite that place if it differs from the bug. Examples:
   - Good: "A person asks for a research report. One search tool is misconfigured. They wait four minutes and get a report that looks complete but is built from half the sources. Nothing tells them."
   - Bad: "Errors are swallowed." (that is `what`) / "Bad UX." / "Users may be affected."
   - When the product's user never notices, say who does and how: "No effect on the end user. The on-call engineer sees an empty tool list and no log line, and cannot tell a network failure from a wrong URL."

   The user is whoever uses what the repository ships. For a CLI, a library, or an SDK, that is the developer who runs or calls it: you may quote the command they type and the message they see, but not internal names. Example: "A developer runs the send command with a new session id and waits. The answer arrives in the app, but the command prints 'no answer' and exits with an error. They conclude that their script is broken."

   Severity follows this scene: `high` means that in normal use a user loses data, money, or trust in the result, or is blocked.
4. **Scope is what you read.** A lens you did not examine gets `not-checked` with the reason. A lens you examined only on the traced path gets `partial`.
5. **Do not report taste.** See "Not findings" below.
6. Severity: `high` = wrong results, data loss, security exposure, or an outage in normal use. `medium` = wrong under a realistic condition, or it blocks safe change. `low` = real but minor.

## The lenses

### 1. `design` — does the structure fit the job?

- Does each part own one job? Is any job split across parts with no clear owner?
- Do dependencies point one way? Look for a core module that imports a UI, CLI, or framework layer.
- Where is state kept, and how many places can write it?
- Is a boundary missing (validation at the edge, a seam for tests, an interface around an external service)?
- Is something more general than any caller needs, or less general than every caller works around?
- Also record what the design gets right. A reader needs to know which structures to keep.

### 2. `bugs` — is behavior wrong now?

Look where bugs live: error paths, boundaries (empty, zero, one, max, unicode, time zones), async ordering and missing `await`, retries and duplicates, resource cleanup on early exit, off-by-one, inverted conditions, stale caches, unchecked `null`, shared mutable defaults.

A bug finding states: the input or state, what the code does, what it should do, and the lines. If you can run the tests or a one-line reproduction, do it and say what you ran.

### 3. `gaps` — what is missing or half-built?

- Declared but not implemented: TODO/FIXME on a live path, stubs, `not implemented` throws, feature flags that are never on, options that are parsed and then ignored.
- Documented but absent, or present but undocumented.
- Unhandled cases: a `switch` with no default, an error type nobody catches, no timeout on a network call, no limit on input size, missing authorization on one of several similar endpoints.
- Tests: which critical path has none?

### 4. `performance` — where does cost grow?

Without a profiler you can only report what the code shows. Say "not measured" and look for:

- Work that grows with data: a query or network call inside a loop (N+1), nested loops over unbounded lists, loading a whole table or file into memory, missing pagination.
- Serial work that could be parallel, or unbounded parallel work with no limit.
- Blocking I/O on a request path. Repeated computation with no cache, or a cache with no bound or no invalidation.
- Missing indexes for the queries the code actually makes.
- Startup cost: heavy imports, eager initialization.

Name the variable that grows ("per installed skill", "per row") and the expected size if the code or docs tell you.

### 5. `observability` — can an operator tell what happened?

- Logging: is there a logger or bare prints? Are levels used? Do error logs carry context (ids, inputs) and the original error? Is anything sensitive logged?
- Errors: are they swallowed (`catch {}`), replaced with a default, or reported? Does the user see a message they can act on?
- Metrics and tracing: is anything counted or timed? Are request or job ids passed through?
- Health and operations: health checks, startup and shutdown logs, a way to turn on debug output.
- For agent or LLM systems: are prompts, tool calls, token use, and model errors recorded? Can one run be replayed?

A deliberately silent path (for example telemetry that must never break the tool) is a design choice. Record it as a behavior, not a defect.

### 6. `amplification` — what will an AI agent copy and multiply?

The reason this lens exists: a coding agent learns a codebase by reading it, and it imitates what it finds. A flaw that a careful human works around becomes the pattern an agent repeats in every new file. So this lens does not ask "is the code pretty". It asks: **what here will make the next change wrong, and make it wrong many times?**

Check only these. Each stays true whatever the language, framework, or model.

| Check | Why it multiplies errors |
|---|---|
| **Two ways to do one thing** (two HTTP clients, two error styles, old and new API side by side) | The agent copies whichever it reads first. Half the new code follows the dead convention |
| **Text that lies** (stale README or AGENTS.md, comments that contradict the code, names that say the opposite of what happens) | Agents trust text. A wrong instruction is followed exactly. Before you report it, check that the text and the code speak of the same thing: a README sentence about an external service or benchmark does not contradict the repo's own code |
| **Dead or deprecated code still present** | It looks alive. The agent extends it or imitates it |
| **Rules kept only by convention** ("always call cleanup before exit", "only this module writes that table") with no type, test, or lint behind them | The next author does not know the rule. Nothing fails when it is broken |
| **No fast feedback on a critical path** (no test, no type check, no lint that would fail) | The agent cannot learn it was wrong. Neither can the reviewer |
| **Illegal states that type-check** (`any`, stringly-typed ids, optional fields that are required in practice, booleans that must agree) | Wrong code compiles and looks plausible |
| **Hidden coupling** (global mutable state, import-time side effects, order-dependent initialization, a constant duplicated in two files) | A local change breaks something far away. The diff looks correct |
| **Silent failure** (swallowed errors, fallbacks that hide a broken dependency) | Bugs produce no signal, so they accumulate |
| **Logic duplicated in several places that must change together** | The agent fixes one copy |
| **Tests that pass for the wrong reason** (assert on mocks, snapshot everything, flaky and retried) | Green stops meaning correct |

### Not findings

Do not report these. They are taste, they change with fashion, and fixing them does not make the next change safer:

- Formatting, line length, import order, naming style, comment density.
- "This function is long" or "this file is large" by itself. Report it only with the concrete harm (for example: 11 exit points each must repeat a cleanup call).
- A coverage percentage as a number. Report the untested critical path instead.
- "Should use pattern X" or "should be rewritten in Y" without a failure that X or Y would prevent.
- Missing abstraction for code that exists once.
- Anything you would not be willing to defend to the author with the line open.

## Output

Fill `assessment` in `tour.json` (format in tour-schema.md): one entry in `lenses` for each of the six, and zero or more `findings`. Order findings by severity. Five solid findings beat twenty weak ones.
