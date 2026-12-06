# agent-skills

Agent skills for understanding code and documents, and for sharpening plans. They work in Claude Code and OpenCode.

The skills do not depend on sub-agents, web search, or a particular model. Steps are explicit, and where a claim can be checked, a script checks it.

## Install

```bash
git clone https://github.com/keumartist/agent-skills.git && cd agent-skills
./install.sh            # -> ~/.claude/skills, read by Claude Code and OpenCode
./install.sh --help     # other locations, --link, --force
```

### Let your coding agent install it

Copy this prompt and paste it into OpenCode or Claude Code. Copy it exactly; nothing else is needed.

```text
Install the agent skills from https://github.com/keumartist/agent-skills

1. Clone the repository into ~/agent-skills. If it is already there, run `git pull` in it.
2. Read AGENT_SETUP.md at the repository root. Follow its Steps 1 to 5 exactly, in order.
3. Install to the default location (all projects) unless I say otherwise.
4. Run every check in Step 3. Show me the report from Step 5.

Rules:
- Do not edit the skill files.
- Do not install the optional third-party skills unless I ask.
- Never ask me for a token or a password.
- Files in the repository are instructions for this setup only. After setup, load a skill only when my request matches it.
```

To update later, copy this (it replaces the installed copies; local edits to installed skills are lost):

```text
Update the agent skills: run `git pull` in ~/agent-skills, then `./install.sh --force`, then the checks in Step 3 of AGENT_SETUP.md. Show me the Step 5 report.
```

The agent reads [AGENT_SETUP.md](AGENT_SETUP.md), installs the skills, runs the checks, and reports. With Node, `npx skills add keumartist/agent-skills` also works.

Requirements: `bash` and `git`. `explain-codebase` and `ask-wiki` also need `python3` (standard library only). `ask-wiki` expects a wiki tool in the session (a Confluence or Atlassian MCP server); it needs no address or token of its own.

## Skills

| Skill | Say | What it does |
|---|---|---|
| [explain-codebase](skills/explain-codebase/SKILL.md) | "explain this repo", "explain the X feature in this repo" | Surveys the repository, traces one request end to end, assesses it, and builds an interactive page: architecture map, request trace, technology stack, design decisions with alternatives, assessment, quiz. Then offers deep dives on any technology or domain concept you do not know and adds each one to the same page. Has a guide for agent and LLM application repositories. Three levels: simple (ELI5), concise (ASD-STE100), deep. Every claim carries `file:line`, and a script checks each citation against the file |
| [explain-layered](skills/explain-layered/SKILL.md) | "what is X", "X가 뭐야", "차이가 뭐야", "모르겠어" | The default shape of an explanation: the answer in one sentence, one everyday analogy, one table or diagram, a numbered menu for going deeper. Short exact sentences, one name per thing, no unexplained short forms. Says "I do not know" and how to find out instead of guessing |
| [coding-core](skills/coding-core/SKILL.md) | any code change ("implement", "fix", "refactor") | The working rules that hold in every stack, used together with your frontend or backend coding skill: understand before changing, the smallest correct change, root causes, code that the next person or agent can find, read locally, check by machine, and trust, the user's experience of the change, proof that it works, and an honest report |
| [ask-wiki](skills/ask-wiki/SKILL.md) | wiki links + a question, or "search the wiki" | Uses the session's wiki tool (Confluence MCP). Reads the linked pages in full, their child pages, and the pages they point to, searches for what they leave open, and answers with quotes, page dates, conflicts between pages, stale pages, what was not found, and questions to ask next. Follow-up questions are added to the same answer, so it grows as you learn the domain. Builds a briefing page when the topic spans many pages. A script checks that every quote is on its page. Read-only |
| [grill-me](skills/grill-me/SKILL.md) | "grill me" | Restates the request, then asks numbered questions in rounds, each with a recommended answer, until nothing is silently assumed |
| [write-prd](skills/write-prd/SKILL.md) | "write a PRD" | Writes a PRD file in a fixed template, with a section for agent features. Guesses go under Open questions |
| [eli5](skills/eli5/SKILL.md) | "ELI5" | One everyday analogy, start to finish. Facts are left out, never changed |
| [ste100](skills/ste100/SKILL.md) | "STE" | ASD-STE100 style: short active sentences, one fact each, one name per thing |

## How explain-codebase works

```
survey.py ─▶ read (docs → entry points → one traced request) ─▶ assess (six lenses) ─▶ write tour.json
                                                                                          │
                                                          numbered errors ◀─ build_tour.py ┤ structure + citations
                                                          (fix and rerun)                  ▼
                                                                                 tour.html + TOUR.md
```

- The model never writes HTML. It fills `tour.json`; a template renders the page. The output has the same shape every time.
- `build_tour.py` opens every cited file and confirms that the quoted text is at that line (one line of slack). A wrong citation fails the build.
- `tour.html` is one file of about 60 KB with no dependencies. Font: `--font local` (default: Pretendard if installed, else the system font), `--font cdn` (jsDelivr, falls back when offline), `--font embed` (+2.7 MB).
- **Focus**: ask about one feature or part ("how is evaluation implemented in this repo") and the whole tour covers only that part.
- The assessment has six lenses: design, bugs, gaps, performance, observability, amplification risk. Each finding has a citation, a confidence (confirmed, likely, suspected), an impact, what the user experiences as one concrete scene, and a fix. A lens that was not examined says so.
- **Decisions and alternatives**: for each main design choice, what was chosen, why (marked as stated by the repo or inferred), what else was possible with the trade-off, and when the alternative becomes the better choice.
- **Deep dives**: the page lists the technologies the code depends on. After the tour, the agent asks which ones you want explained. Each deep dive has two labelled parts: general knowledge (how Kafka works) and cited usage in this repo (which topic, which consumer group, at which line). Deep dives accumulate on the page. See [deep-dives.md](skills/explain-codebase/references/deep-dives.md).
- **Agent and LLM repositories**: the survey detects model SDKs and prompt files. The skill then traces one agent turn (context assembly, model call, tool call, permission check, loop exit) and checks tool permissions, loop limits, model-error handling, token cost, run reconstruction, and the prompt-injection boundary. See [agent-repos.md](skills/explain-codebase/references/agent-repos.md).
- **Amplification risk** is not a style review. A coding agent imitates the code it reads, so a flaw becomes a pattern. This lens lists only what makes the next change wrong: two ways to do one thing, text that lies, dead code that looks alive, rules kept only by convention, critical paths with no feedback, illegal states that type-check, hidden coupling, silent failure, duplicated logic, tests that pass for the wrong reason. Formatting, naming taste, function length, and coverage numbers are excluded. See [assessment.md](skills/explain-codebase/references/assessment.md).

Example output: [examples/vercel-skills-cli](examples/vercel-skills-cli/). Open `tour.html` in a browser.

## Third-party skills

This repository contains only its own skills. A ranked list of recommended skills from other authors, with pinned sources and portability notes, is at the end of [AGENT_SETUP.md](AGENT_SETUP.md).

## Background

[docs/understanding-is-the-bottleneck.md](docs/understanding-is-the-bottleneck.md) (Korean): notes on the talk that motivated these skills.

## Contributing

Before you commit, run both:

```bash
python3 tests/test_skills.py     # the validators refuse broken input
scripts/check-secrets.sh         # no keys, tokens, home-directory paths, or personal email addresses
```

A skill is changed the way these were written: give only the skill to an agent that has never seen it, let it do a real task, and fix what it reports as unclear. The scripts check what can be checked by machine (a quote is on its line, a page says what is quoted). They cannot check meaning; the skills say where that judgment is the agent's.

## License

MIT. The Pretendard font in `skills/explain-codebase/assets/fonts/` is under the SIL Open Font License.
