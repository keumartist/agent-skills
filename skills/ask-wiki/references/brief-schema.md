# brief.json format

One JSON object. Strict JSON: double quotes, no comments, no trailing commas. Inside a string write `\"` for a quote and `\n` for a line break. Backticks render as `code`.

`CITES` is a list of `{"page": "<page id>", "quote": "exact words copied from that page"}`. The page must have been saved with `wiki.py save`. The quote is copied exactly (spacing and letter case do not matter) and is long enough to be specific: a whole phrase, not one word. The build fails if the words are not on the page.

Do not write a `sources` field. The build script creates it from the saved metadata of every cited page.

```json
{
  "meta": {"question": "How do we retry failed payments?", "language": "ko", "generated": "2026-01-31"},

  "answer": "Failed card payments are retried 3 times over 7 days, then the subscription is paused.",
  "confidence": "medium",
  "confidenceWhy": "One current spec states it; an older runbook says 5 retries.",

  "points": [
    {"title": "3 retries over 7 days",
     "text": "The retry job runs on day 1, 3, and 7 after the first failure.",
     "cites": [{"page": "123456", "quote": "retries on day 1, day 3 and day 7"}]}
  ],

  "details": [
    {"title": "What the customer sees",
     "text": "An email after each failed attempt. The last one says the subscription is paused.",
     "cites": [{"page": "123456", "quote": "sends the dunning email after each attempt"}]}
  ],

  "conflicts": [
    {"topic": "Number of retries",
     "a": {"claim": "3 retries", "cites": [{"page": "123456", "quote": "retries on day 1, day 3 and day 7"}]},
     "b": {"claim": "5 retries", "cites": [{"page": "98765", "quote": "the job retries five times"}]},
     "verdict": "The spec was updated in 2026 and the runbook in 2024. Believe the spec; the runbook is stale."}
  ],

  "timeline": [
    {"date": "2024-03", "event": "Retry count set to 5.", "cites": [{"page": "98765", "quote": "the job retries five times"}]}
  ],

  "glossary": [{"term": "Dunning", "meaning": "Contacting a customer about a failed payment."}],

  "notFound": ["Who owns the retry job today"],
  "searches": ["type = page and (title ~ \"payment retry\" or text ~ \"payment retry\")", "결제 재시도 --title"],
  "next": ["Who owns the retry job and where is its dashboard?", "Why was the retry count reduced from 5 to 3?"]
}
```

| Field | Rule |
|---|---|
| `meta.question` | required, in the user's words. `language`: `"ko"` or `"en"` sets the page labels |
| `answer` | required. 1 to 3 sentences. The direct answer, not an introduction |
| `confidence`, `confidenceWhy` | required. `high`, `medium`, or `low`, and one line of reason |
| `points` | 1 to 9. `title`, `text`, `cites` (1 or more). The facts the answer rests on |
| `details` | optional. Same shape. Collapsed on the page. Steps, numbers, exceptions |
| `conflicts` | optional. `topic`, `a` and `b` (each `claim` + `cites`), `verdict` |
| `followUps` | optional; grows with each follow-up question and is never trimmed. `question` (unique), `answer`, `points` (`title`, `text`, `cites`), optional `background`: a list of `{title, text}` with no cites (general knowledge that is not from the wiki, shown under its own label). Example: `"followUps": [{"question": "대사가 뭐야?", "answer": "...", "points": [{"title": "...", "text": "...", "cites": [{"page": "201", "quote": "..."}]}], "background": [{"title": "대사(reconciliation)", "text": "..."}]}]` |
| `timeline` | optional. `date`, `event`, `cites`. `date` is when the event happened, as the page states it, and the quote must show it. A page's last-updated date is not an event date; if that is all you have, write the event as "page updated" |
| `glossary` | optional. `term`, `meaning`. Terms as this wiki uses them. A general-knowledge meaning belongs in a follow-up's `background` |
| `notFound` | required list, may be empty. Sub-questions the wiki did not answer |
| `searches` | required, 1 or more. Every query you ran |
| `next` | required, 2 or more. Questions to ask next |
