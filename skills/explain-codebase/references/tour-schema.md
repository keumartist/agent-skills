# tour.json format

One JSON object. Strict JSON: double quotes, no comments, no trailing commas. Inside a string, write `\"` for a quote and `\n` for a line break. Backticks in text render as `code`.

`TEXT` means a string. `LEVELS` means an object with all three of `eli5`, `ste`, `deep`.
`CITES` means a list of `{"file": "repo/relative/path.ts", "line": 42, "end": 48, "quote": "exact text from that line"}`.
`file`, `line`, and `quote` are all required. `end` is optional. `quote` is a short exact copy of one line (or part of one line) inside `line..end`; one line of slack is allowed on each side. The build script rejects a citation with no quote, and a quote that is not there.

```json
{
  "meta": {"name": "project name", "source": "github.com/owner/repo", "commit": "abc1234", "language": "ko", "generated": "2026-01-31"},

  "oneLiner": {"eli5": "...", "ste": "...", "deep": "..."},

  "analogy": {"title": "the one analogy used by every eli5 text",
              "pairs": [{"part": "Router", "like": "the receptionist who sends you to the right desk"}]},

  "components": [
    {"id": "router", "name": "Router", "layer": 0,
     "role": "one line: the job this part owns",
     "paths": ["src/router/"],
     "detail": {"eli5": "...", "ste": "...", "deep": "..."},
     "cites": [{"file": "src/router/index.ts", "line": 12, "quote": "export function route("}]}
  ],

  "edges": [{"from": "router", "to": "auth", "label": "request + session cookie"}],

  "traces": [
    {"title": "POST /orders", "scenario": "A signed-in user submits a cart with 2 items. (example)",
     "steps": [
       {"title": "Match the route", "component": "router",
        "text": {"eli5": "...", "ste": "...", "deep": "..."},
        "cites": [{"file": "src/router/index.ts", "line": 40, "quote": "app.post('/orders'"}]}
     ]}
  ],

  "remember": ["most-misunderstood fact first", {"eli5": "...", "ste": "...", "deep": "..."}],

  "codeMap": [{"task": "Add a new API endpoint", "paths": ["src/router/", "src/handlers/"], "note": "register in routes.ts"}],

  "behaviors":    [{"when": "the token is expired", "then": "returns 401; the client refreshes and retries once", "cites": [CITE]}],
  "invariants":   [{"rule": "only OrderService writes the orders table", "why": "keeps stock counts consistent", "cites": [CITE]}],
  "crossCutting": [{"topic": "Error handling", "how": "handlers throw AppError; one middleware maps it to a response", "cites": [CITE]}],

  "glossary": [{"term": "Tenant", "meaning": "one customer organization; every row carries tenant_id"}],

  "firstChange": {"openFirst": ["src/router/routes.ts"],
                  "commands": [{"cmd": "pnpm dev", "does": "starts the API on :3000"}],
                  "gotchas": ["migrations run on start"]},

  "quiz": [{"q": "A request arrives with an expired token. What does the server do?",
            "choices": ["Returns 401", "Refreshes the token itself", "Redirects to /login"],
            "answer": 0,
            "why": "AuthGuard rejects it. Refresh is the client's job. A redirect happens only in the web app, not the API.",
            "cites": [{"file": "src/auth/guard.ts", "line": 31, "quote": "throw new Unauthorized("}]}],

  "stack": [
    {"name": "Kafka", "kind": "messaging",
     "what": "A log that services append events to and other services read from, each at its own pace.",
     "here": "Carries order events from the API to the billing worker.",
     "concepts": ["topic", "partition", "consumer group", "offset commit"],
     "cites": [{"file": "src/events/producer.ts", "line": 14, "quote": "producer.send({ topic: 'orders'"}]}
  ],

  "decisions": [
    {"decision": "How do the API and the billing worker communicate?",
     "chosen": "Asynchronously, through a Kafka topic.",
     "why": "Billing must not slow down or fail the checkout request.", "basis": "stated",
     "whyCite": {"file": "docs/adr/0003-async-billing.md", "line": 5, "quote": "must not block checkout"},
     "alternatives": [
       {"option": "Direct HTTP call", "tradeoff": "Simpler and immediately consistent, but checkout fails when billing is down."},
       {"option": "Database outbox table polled by the worker", "tradeoff": "No broker to operate, but adds polling delay and load on the database."}],
     "switchWhen": "At low volume with one team, the outbox table is enough.",
     "cites": [{"file": "docs/adr/0003-async-billing.md", "line": 5, "quote": "must not block checkout"}]}
  ],

  "deepDives": [
    {"topic": "Kafka",
     "generalBasis": "checked",
     "sources": [{"title": "kafkajs v2.2.4 README", "url": "https://github.com/tulios/kafkajs/tree/v2.2.4"},
                 {"title": "Installed package", "path": "node_modules/kafkajs/README.md"}],
     "summary": {"eli5": "...", "ste": "...", "deep": "..."},
     "general": [{"title": "Topic and partition", "text": "A topic is a named log. It is split into partitions; order is kept only inside one partition."},
                 {"title": "Consumer group", "text": "Readers that share a group id split the partitions among themselves, so each event is handled once per group."}],
     "inRepo": [{"title": "One topic, keyed by order id", "text": "All events of one order go to the same partition, so they stay in order.",
                 "cites": [{"file": "src/events/producer.ts", "line": 14, "quote": "key: order.id"}]}],
     "pitfalls": [{"text": "Committing the offset before the work is done loses events on a crash. This repo commits after the handler returns.",
                   "cites": [{"file": "src/billing/consumer.ts", "line": 40, "quote": "await commitOffsets("}]}],
     "check": [{"q": "Two billing workers run. Does each order event get billed twice?", "a": "No. They share the consumer group `billing`, so each partition is read by one of them."}],
     "learnNext": ["Idempotent handlers", "Dead-letter topics"]}
  ],

  "assessment": {
    "lenses": [
      {"lens": "design",        "status": "checked",     "summary": "Clear layers; one cycle between orders and billing."},
      {"lens": "bugs",          "status": "partial",     "summary": "Checked the order path only. One likely bug."},
      {"lens": "gaps",          "status": "checked",     "summary": "No timeout on the payment call."},
      {"lens": "performance",   "status": "partial",     "summary": "Not measured. One N+1 query on the list endpoint."},
      {"lens": "observability", "status": "checked",     "summary": "Structured logs with request id. No metrics."},
      {"lens": "amplification", "status": "checked",     "summary": "Two HTTP clients in use; new code copies either."}
    ],
    "findings": [
      {"lens": "bugs", "severity": "high", "confidence": "likely",
       "title": "Refund amount ignores partial shipments",
       "what": "`refund()` reads `order.total`, not the shipped amount.",
       "impact": "The refund total is the order total, not the returned items' total.",
       "userImpact": "A customer returns 1 of 3 items and is refunded for all 3. Support must call them to ask for money back.",
       "fix": "Compute from shipped line items; add a test with a partial shipment.",
       "cites": [{"file": "src/billing/refund.ts", "line": 58, "quote": "const amount = order.total"}]}
    ]
  },

  "unread": ["src/legacy/: skimmed only", "infra/: not read"]
}
```

## Field rules (the build script enforces these)

| Field | Rule |
|---|---|
| `meta.focus` | optional TEXT. Set it when the tour covers one feature or part; the page shows it under the title |
| `meta.name` | required. `language`: `"ko"` or `"en"` sets the page labels |
| `oneLiner` | LEVELS, required |
| `analogy` | optional; shown at the simple level |
| `components` | 3 to 9. `id`: lowercase, digits, hyphens, unique. `layer`: integer row, 0 = nearest the user or input; parts on the same row sit side by side. `paths` and `cites`: at least one each. `detail`: LEVELS. `role`: TEXT or LEVELS |
| `edges` | 2 or more. `from` and `to` are component ids. `label` required |
| `traces` | 1 to 4. Each has `title`, `scenario`, and 3 to 9 `steps`. Each step: `title`, `component` (an id), `text` (LEVELS), `cites` (1 or more) |
| `remember` | 1 to 5 items, TEXT or LEVELS |
| `codeMap` | 3 or more. `task` + `paths` (must exist) + optional `note` |
| `behaviors`, `invariants`, `crossCutting` | optional lists; every item needs `cites` |
| `glossary` | optional. Terms a newcomer does not know |
| `firstChange` | optional. `openFirst` paths must exist |
| `quiz` | 4 to 16. 3 or 4 `choices`. `answer` is the 0-based index. `why` + `cites` required. Vary the answer position |
| `assessment.lenses` | required: exactly one entry for each of `design`, `bugs`, `gaps`, `performance`, `observability`, `amplification`. `status`: `checked`, `partial`, or `not-checked`. `summary`: one line (for `not-checked`, the reason) |
| `assessment.findings` | list, may be empty. `lens` (one of the six), `severity` (`high`, `medium`, `low`), `confidence` (`confirmed`, `likely`, `suspected`), `title`, `what`, `impact`, `userImpact` (what the person using the product experiences, as one concrete scene; see assessment.md), `fix`, `cites` (1 or more). A lens with `not-checked` cannot have findings |
| `stack` | required, 1 or more. `name`, `what`, `here`, `cites` (1 or more); `kind` and `concepts` optional |
| `decisions` | required, 1 or more. `decision`, `chosen`, `why`, `basis` (`stated` or `inferred`), `alternatives` (1 to 4 `{option, tradeoff}`), `cites` (1 or more); `switchWhen` optional. When `basis` is `stated`, `whyCite` is required: one CITE of the repo text that gives the reason |
| `deepDives` | optional; added on request and never removed. `topic` (unique), `generalBasis` (`checked` = you read the sources listed in `sources`, 1 or more `{title, url}` or `{title, path}`; `memory` = written from memory, shown with a warning), `summary` (LEVELS), `general` (1 or more `{title, text}`, no cites: it is general knowledge), `inRepo` (1 or more `{title, text, cites}`); optional `pitfalls` (`{text, cites?}`), `check` (`{q, a}`), `learnNext` |
| `unread` | required list; `[]` only if you read everything in scope |

Every path and citation is repo-relative. No absolute paths.

## Warnings

The script also prints warnings. They do not stop the build, but fix them: a quiz whose correct choice is the longest and more than 1.6 times as long as the next one (make the choices similar in length and equally specific: trim the right one or make the wrong ones as concrete; do not make the right one vague), and a `meta.language` other than `ko` or `en` (labels fall back to English).

`CITE` in the example stands for a full `{"file", "line", "quote"}` object. Every `cites` list needs at least one.

The script cannot check meaning. It does not know whether a line proves the sentence, whether `confirmed` or `stated` is deserved, whether a quiz answer is right, or whether general knowledge in a deep dive is true. Those checks are yours (SKILL.md Step 7).
