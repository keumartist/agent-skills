# tour.json format

One JSON object. Strict JSON: double quotes, no comments, no trailing commas. Inside a string, write `\"` for a quote and `\n` for a line break. Backticks in text render as `code`.

`TEXT` means a string. `LEVELS` means an object with all three of `eli5`, `ste`, `deep`.
`CITES` means a list of `{"file": "repo/relative/path.ts", "line": 42, "end": 48, "quote": "exact text from that line"}`.
`end` is optional. `quote` is a short exact copy of one line (or part of one line) inside `line..end`. The build script rejects a quote that is not there.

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

  "behaviors":    [{"when": "the token is expired", "then": "returns 401; the client refreshes and retries once", "cites": []}],
  "invariants":   [{"rule": "only OrderService writes the orders table", "why": "keeps stock counts consistent", "cites": []}],
  "crossCutting": [{"topic": "Error handling", "how": "handlers throw AppError; one middleware maps it to a response", "cites": []}],

  "glossary": [{"term": "Tenant", "meaning": "one customer organization; every row carries tenant_id"}],

  "firstChange": {"openFirst": ["src/router/routes.ts"],
                  "commands": [{"cmd": "pnpm dev", "does": "starts the API on :3000"}],
                  "gotchas": ["migrations run on start"]},

  "quiz": [{"q": "A request arrives with an expired token. What does the server do?",
            "choices": ["Returns 401", "Refreshes the token itself", "Redirects to /login"],
            "answer": 0,
            "why": "AuthGuard rejects it. Refresh is the client's job. A redirect happens only in the web app, not the API.",
            "cites": [{"file": "src/auth/guard.ts", "line": 31, "quote": "throw new Unauthorized("}]}],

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
       "impact": "A customer who received 1 of 3 items is refunded for all 3.",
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
| `assessment.findings` | list, may be empty. `lens` (one of the six), `severity` (`high`, `medium`, `low`), `confidence` (`confirmed`, `likely`, `suspected`), `title`, `what`, `impact`, `fix`, `cites` (1 or more). A lens with `not-checked` cannot have findings |
| `unread` | required list; `[]` only if you read everything in scope |

Every path and citation is repo-relative. No absolute paths.
