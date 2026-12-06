# agent-skills

Agent skills for understanding code and documents, and for sharpening plans. They work in Claude Code and OpenCode.

The skills do not depend on sub-agents, web search, or a particular model. Steps are explicit, and where a claim can be checked, a script checks it.

## Install

```bash
git clone https://github.com/keumartist/agent-skills.git && cd agent-skills
./install.sh            # -> ~/.claude/skills, read by Claude Code and OpenCode
./install.sh --help     # other locations, --link, --force
```

Or hand [AGENT_SETUP.md](AGENT_SETUP.md) to your coding agent. It installs the skills, verifies them, and learns when to use each one. With Node: `npx skills add keumartist/agent-skills`.

Requirements: `bash` and `git`. `explain-codebase` and `ask-wiki` also need `python3` (standard library only). `ask-wiki` reads `WIKI_BASE_URL` and `WIKI_TOKEN` from the environment, or uses a Confluence MCP server if one is connected.

## Skills

| Skill | Say | What it does |
|---|---|---|
| [explain-codebase](skills/explain-codebase/SKILL.md) | "explain this repo" | Surveys the repository, traces one request end to end, assesses it, and builds an interactive page: architecture map, request trace, code map, assessment, quiz. Three levels: simple (ELI5), concise (ASD-STE100), deep. Every claim carries `file:line`, and a script checks each citation against the file |
| [ask-wiki](skills/ask-wiki/SKILL.md) | "search the wiki" | Searches a Confluence wiki several ways, reads the pages in full, and answers with quotes, page dates, conflicts between pages, stale pages, what was not found, and questions to ask next. Builds a briefing page when the topic spans many pages. A script checks that every quote is on its page. Read-only |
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
- `build_tour.py` opens every cited file and confirms that the quoted text is at that line. A wrong citation fails the build.
- `tour.html` is one file of about 60 KB with no dependencies. Font: `--font local` (default: Pretendard if installed, else the system font), `--font cdn` (jsDelivr, falls back when offline), `--font embed` (+2.7 MB).
- The assessment has six lenses: design, bugs, gaps, performance, observability, amplification risk. Each finding has a citation, a confidence (confirmed, likely, suspected), an impact, and a fix. A lens that was not examined says so.
- **Amplification risk** is not a style review. A coding agent imitates the code it reads, so a flaw becomes a pattern. This lens lists only what makes the next change wrong: two ways to do one thing, text that lies, dead code that looks alive, rules kept only by convention, critical paths with no feedback, illegal states that type-check, hidden coupling, silent failure, duplicated logic, tests that pass for the wrong reason. Formatting, naming taste, function length, and coverage numbers are excluded. See [assessment.md](skills/explain-codebase/references/assessment.md).

Example output: [examples/vercel-skills-cli](examples/vercel-skills-cli/). Open `tour.html` in a browser.

## Third-party skills

This repository contains only its own skills. A ranked list of recommended skills from other authors, with pinned sources and portability notes, is at the end of [AGENT_SETUP.md](AGENT_SETUP.md).

## Background

[docs/understanding-is-the-bottleneck.md](docs/understanding-is-the-bottleneck.md) (Korean): notes on the talk that motivated these skills.

## Contributing

Run `scripts/check-secrets.sh` before you commit. It scans for keys, tokens, home-directory paths, and personal email addresses.

## License

MIT. The Pretendard font in `skills/explain-codebase/assets/fonts/` is under the SIL Open Font License.
