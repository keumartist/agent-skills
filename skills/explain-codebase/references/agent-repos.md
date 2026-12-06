# Agent and LLM application repositories

Read this when the repository calls a language model: an agent, a chat app, a RAG service, a coding tool, an MCP server, an evaluation harness. The survey prints "Agent and LLM signals" when it finds model SDKs, prompt files, or tool definitions.

An agent repo has the same parts as any program, plus a loop whose next step is chosen by a model. Most of what matters is not in the functions. It is in what the model is shown, what it is allowed to do, and what happens when it is wrong.

## What to find while reading

Answer each from the code, with the line. "Not present" is a valid and useful answer.

| Question | Where it usually lives |
|---|---|
| **Entry**: what starts a run (user message, webhook, schedule, another agent)? | CLI or HTTP handler, queue consumer |
| **Context assembly**: what is put in front of the model, in what order? System prompt, tool definitions, history, retrieved documents, memory, files | prompt templates, a `build_messages` / `context` module, prompt files (`.md`, `.txt`, `.yaml` templates, a `prompts.py`). The survey lists them |
| **Model call**: which provider and model, which parameters (max tokens, temperature, thinking or reasoning settings), streaming or not | a client wrapper; search for the SDK import |
| **Tools**: each tool's name, description, input schema, and what it really does. Which tools write, delete, spend money, or reach the network? | tool registry, MCP server definitions, function schemas. With one general tool (a shell, a code runner), the real boundary is the execution environment (local process, container, sandbox); read that instead |
| **Loop**: what makes it continue and what makes it stop? Max steps, token budget, timeout, a stop tool, a human approval | the agent loop or graph definition |
| **State and memory**: what survives between steps, between turns, between sessions? Where is it stored? What is summarized or dropped when the context is full? | session store, memory module, compaction code |
| **Sub-agents and orchestration**: who delegates to whom, with what context, and how are results merged? | orchestrator, graph, handoff code |
| **Permissions and sandbox**: what can the agent touch? Who approves a risky action? | permission checks, sandbox setup, allow-lists |
| **Output**: how does a result reach the user? Parsing, validation, structured output, citations | response parser, schema validation |

## The trace to follow

Follow one agent turn that uses a tool, end to end:

1. Input arrives.
2. Context is assembled (list exactly what goes in).
3. The model is called.
4. The response is parsed; a tool call is extracted.
5. The permission check runs (or does not).
6. The tool runs; its result is turned into a message.
7. The loop decides to continue or stop.
8. The final output is returned.

Use real values from a test, a fixture, or an example in the repo. If the repo has more than one mode (chat, background job, benchmark or batch run), trace the most used one and name the others in `unread`; note any limits that differ per mode (step limit, time limit, cost limit).

**Nested loops and graphs.** When the program is a pipeline or graph that contains agent loops (a supervisor that starts researchers, a planner that starts workers), write two traces: trace 1 follows the outer flow from input to output in a few steps; trace 2 follows one turn of the innermost loop that calls tools. Say in each scenario which level it is.

Add these to `components` only when they exist as real parts: context builder, model client, tool registry, loop or orchestrator, memory, permission gate.

## Extra checks for each assessment lens

Same rules as assessment.md: evidence, confidence, concrete impact, no taste.

**design**
- Is prompt text separated from logic, or built by string concatenation spread over many files?
- Is there one model client, or several call sites with different parameters?
- Is the loop explicit (you can point at the stop condition) or implicit in a framework?
- Does a tool do one thing, with a description that tells the model when not to use it?

**bugs**
- Model output is used without validation (JSON parsed with no schema, a tool name trusted, an index used unchecked).
- A tool error is dropped, so the model never learns that the call failed.
- The loop has no step limit, or the limit is not checked on every path.
- History is truncated in a way that can split a tool call from its result.
- Concurrent tool calls write the same state.
- A catch-all `except` or `catch` around the loop that turns every failure into a normal-looking result.
- Tool lookup by a model-chosen name outside the error handling.
- Tool results, error strings, or scratchpad text that end up in the final output as if they were findings.

**gaps**
- No handling for: rate limit, timeout, refusal, empty response, truncated response (max tokens reached), malformed tool call.
- No retry, or a retry with no backoff and no limit.
- No cancellation path for a long run.
- Tool definitions exist with no implementation, or implementations that are not registered.

**performance** (cost and latency are the performance of an agent)
- What grows per step: is the whole history resent every time with no caching or compaction?
- Large tool results put into context whole (files, search results, logs).
- Serial model calls that are independent of each other.
- A large model used for a trivial step (routing, classification).
- No token or cost budget per run, or a budget that is tracked but can be silently off.
- Fan-out (parallel sub-agents or tool calls) with no cap, or a cap with no rule for the overflow.
- Clients, tool lists, or model objects rebuilt on every step instead of once per run.
- Prompt caching: is it used, and does the message order keep the cached prefix stable?
- Recovery from the context limit: what is cut, and is the cut measured in tokens or guessed from characters?

**observability**
- Can one run be reconstructed afterwards: prompts, model responses, tool calls with arguments and results, timings, token counts?
- Is there a run id or trace id carried through every step?
- Are model errors and refusals logged with the request that caused them?
- Do logs contain secrets or user data from prompts?
- Is there a saved record of each run (a trajectory or transcript file)? Is it exactly what the model saw, or a different view?
- Is there an evaluation set, and does anything run it automatically? An evaluation judged by a model is not a unit test; name which one the repo has.

**amplification**
- Prompts or tool descriptions that contradict the code (a description promises a behavior the tool does not have). The model, like any reader, trusts the text.
- Two prompt-building paths or two tool-calling conventions side by side.
- Behavior that depends on exact prompt wording with no test or eval to catch a regression.
- Safety or permission rules that exist only as sentences in a prompt, with no check in code.
- Dead prompts and dead tools that are still registered.

**Security is part of every lens here.** Answer these three directly, each with a line or "not present":

1. Which input is untrusted (web pages, documents, tool results, other agents' messages)?
2. Can untrusted text reach a tool that writes, deletes, sends data, or runs commands? What stands in between (a permission check, an allow-list, a human approval)?
3. What does a model-chosen command inherit: environment variables, API keys, the file system, the network?

Put the three answers in one `crossCutting` entry with the topic "Trust boundary", cited. Report the trust boundary even when you find no flaw. Judge severity by how the project says it is meant to be used (a local developer tool is not a hosted service).

## When the focus is evaluation

"How is evaluation implemented" is a common question for an agent repo. Find and cite each of these, or say "not present":

- **Dataset**: where the cases come from, how many, what one case looks like (quote one).
- **Runner**: what starts a run, how the agent under test is called, concurrency, retries, timeouts.
- **Scoring**: an exact check, a rule, a test suite, or a model acting as judge. For a judge: its prompt, its model, its output schema, and whether its verdicts were ever checked against people.
- **Metrics and aggregation**: what number comes out, how per-case results become that number, what counts as a pass.
- **Reproducibility**: fixed seeds, pinned models and versions, cached responses, recorded runs.
- **Cost and time** of one full run, if the repo states it.
- **Where results go**: files, a dashboard, a tracing service, CI.

Each item that exists becomes a component, a `behaviors` entry, or a `crossCutting` entry, with its citation. Each item that does not exist is named in the lens summary with what you searched for.

Trace one case from the dataset to its score (this is the tour's trace; do not also trace an agent turn). Typical findings: a judge that is never validated, a metric that hides failed or skipped cases, answers leaking into the prompt, scores that change between identical runs, an evaluation that nothing runs automatically.

## Decisions worth recording for an agent repo

When you fill `decisions`, these are the choices a newcomer most needs explained, each with its alternatives:

- Single loop or orchestrator with sub-agents.
- Framework (and which) or a hand-written loop.
- How context is kept within limits: truncation, summarization, retrieval, sub-agents.
- Where memory lives and what is written to it.
- Tool granularity: few general tools or many narrow ones.
- Human approval: before every action, only risky actions, or never.
- Structured output by schema, by tool call, or by parsing free text.
- Model choice per step.
- Where tools run: in the host process, a container, or a sandbox.
