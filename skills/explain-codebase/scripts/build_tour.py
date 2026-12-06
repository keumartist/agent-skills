#!/usr/bin/env python3
"""Validate tour.json against the repo, then build tour.html (and TOUR.md).

Usage:
  python3 build_tour.py TOUR_JSON --repo REPO_DIR [--out DIR] [--check-only] [--no-verify]

Checks structure, cross-references, and every citation (file exists, line in range, quote matches).
Exit code 1 and a numbered error list if anything fails. Standard library only.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "tour-template.html")
MARK = "/*__TOUR_DATA__*/null"
FONT_MARK = "/*__FONT_FACE__*/"
FONT = os.path.join(HERE, "..", "assets", "fonts", "PretendardVariable.woff2")
LEVELS = ("eli5", "ste", "deep")
REQUIRE_NEW = True
errors, warnings = [], []


def err(where, msg):
    errors.append(f"{where}: {msg}")


def warn(where, msg):
    warnings.append(f"{where}: {msg}")


def is_text(v):
    if isinstance(v, str):
        return bool(v.strip())
    if isinstance(v, dict):
        return any(isinstance(v.get(k), str) and v[k].strip() for k in LEVELS)
    return False


def need_text(obj, key, where, all_levels=False):
    v = obj.get(key) if isinstance(obj, dict) else None
    if not is_text(v):
        err(where, f'"{key}" is missing or empty (string, or object with eli5/ste/deep)')
        return
    if isinstance(v, dict):
        bad = [k for k in v if k not in LEVELS]
        if bad:
            err(where, f'"{key}" has unknown level keys {bad}; allowed: eli5, ste, deep')
        if all_levels:
            miss = [k for k in LEVELS if not (isinstance(v.get(k), str) and v[k].strip())]
            if miss:
                err(where, f'"{key}" must have all three levels; missing {miss}')
    elif all_levels:
        err(where, f'"{key}" must be an object with eli5, ste, and deep versions')


def need_list(obj, key, where, lo=0, hi=None):
    v = obj.get(key)
    if v is None and lo == 0:
        return []
    if not isinstance(v, list):
        err(where, f'"{key}" must be a list')
        return []
    if len(v) < lo:
        err(where, f'"{key}" needs at least {lo} items, has {len(v)}')
    if hi is not None and len(v) > hi:
        err(where, f'"{key}" allows at most {hi} items, has {len(v)}; merge or cut')
    return v


_cache = {}


def lines_of(repo, rel):
    key = (repo, rel)
    if key not in _cache:
        p = os.path.join(repo, rel)
        if not os.path.isfile(p):
            _cache[key] = None
        else:
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                _cache[key] = f.read().splitlines()
    return _cache[key]


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def check_cites(cites, where, repo, verify, required):
    if cites is None:
        cites = []
    if not isinstance(cites, list):
        err(where, '"cites" must be a list of {file, line, end?, quote?}')
        return
    if required and not cites:
        err(where, "needs at least one citation (cites: [{file, line, quote}])")
    for i, c in enumerate(cites):
        w = f"{where}.cites[{i}]"
        if not isinstance(c, dict) or not isinstance(c.get("file"), str):
            err(w, 'each citation needs "file" (repo-relative path)')
            continue
        f = c["file"]
        if f.startswith("/") or ".." in f.split("/"):
            err(w, f'"{f}" must be a repo-relative path')
            continue
        line, end = c.get("line"), c.get("end", c.get("line"))
        if not isinstance(line, int) or isinstance(line, bool) or line < 1:
            err(w, '"line" is required and must be a positive integer')
            continue
        if not isinstance(c.get("quote"), str) or len(norm(c["quote"])) < 3:
            err(w, '"quote" is required: copy a short exact piece of the cited line')
            continue
        if not verify:
            continue
        ls = lines_of(repo, f)
        if ls is None:
            err(w, f'file not found in repo: "{f}"')
            continue
        if not isinstance(end, int) or end < line:
            err(w, '"end" must be an integer >= "line"')
            continue
        if end > len(ls):
            err(w, f'{f} has {len(ls)} lines; citation says {line}-{end}')
            continue
        q = c.get("quote")
        if q:
            lo, hi = max(0, line - 2), min(len(ls), end + 1)
            if norm(q) not in norm("\n".join(ls[lo:hi])):
                found = [n + 1 for n, l in enumerate(ls) if norm(q) and norm(q) in norm(l)]
                hint = f" The quote appears at line(s) {found[:5]}; fix \"line\"." if found else \
                    " The quote does not appear in the file; reopen the file and copy the text exactly."
                err(w, f'quote not found at {f}:{line}.{hint}')


def check_paths(paths, where, repo, verify):
    if not isinstance(paths, list):
        err(where, '"paths" must be a list of repo-relative paths')
        return
    for p in paths:
        if not isinstance(p, str):
            err(where, "path entries must be strings")
        elif verify and not os.path.exists(os.path.join(repo, p.rstrip("/"))):
            err(where, f'path not found in repo: "{p}"')


def validate(t, repo, verify):
    if not isinstance(t, dict):
        err("root", "tour.json must be a JSON object")
        return
    meta = t.get("meta") or {}
    if not isinstance(meta.get("name"), str) or not meta.get("name"):
        err("meta", '"name" is required')
    if "focus" in meta and (not isinstance(meta["focus"], str) or not meta["focus"].strip()):
        err("meta", '"focus" must be a non-empty string (the feature or part this tour covers), or be left out')
    if meta.get("language") not in (None, "ko", "en"):
        warn("meta", 'language is not "ko" or "en"; UI labels fall back to English')
    need_text(t, "oneLiner", "root", all_levels=True)

    ids = set()
    comps = need_list(t, "components", "root", 3, 9)
    for i, c in enumerate(comps):
        w = f"components[{i}]"
        if not isinstance(c, dict):
            err(w, "must be an object")
            continue
        cid = c.get("id")
        if not isinstance(cid, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", cid or ""):
            err(w, '"id" must be lowercase letters, digits, hyphens')
        elif cid in ids:
            err(w, f'duplicate id "{cid}"')
        else:
            ids.add(cid)
        if not isinstance(c.get("name"), str) or not c.get("name"):
            err(w, '"name" is required')
        need_text(c, "role", w)
        need_text(c, "detail", w, all_levels=True)
        if not isinstance(c.get("layer", 0), int):
            err(w, '"layer" must be an integer (0 = closest to the user/input)')
        check_paths(c.get("paths", []), w, repo, verify)
        if not c.get("paths"):
            err(w, '"paths" needs at least one folder or file that implements this component')
        check_cites(c.get("cites"), w, repo, verify, required=True)

    for i, e in enumerate(need_list(t, "edges", "root", 2)):
        w = f"edges[{i}]"
        if not isinstance(e, dict):
            err(w, "must be an object")
            continue
        for k in ("from", "to"):
            if e.get(k) not in ids:
                err(w, f'"{k}": "{e.get(k)}" is not a component id {sorted(ids)}')
        if not e.get("label"):
            err(w, '"label" is required: say WHAT flows on this arrow (data, call, event)')

    traces = need_list(t, "traces", "root", 1, 4)
    for i, tr in enumerate(traces):
        w = f"traces[{i}]"
        if not isinstance(tr, dict):
            err(w, "must be an object")
            continue
        for k in ("title", "scenario"):
            if not tr.get(k):
                err(w, f'"{k}" is required')
        for j, s in enumerate(need_list(tr, "steps", w, 3, 9)):
            ws = f"{w}.steps[{j}]"
            if not isinstance(s, dict):
                err(ws, "must be an object")
                continue
            if not s.get("title"):
                err(ws, '"title" is required')
            if s.get("component") not in ids:
                err(ws, f'"component": "{s.get("component")}" is not a component id {sorted(ids)}')
            need_text(s, "text", ws, all_levels=True)
            check_cites(s.get("cites"), ws, repo, verify, required=True)

    for i, r in enumerate(need_list(t, "remember", "root", 1, 5)):
        if not is_text(r):
            err(f"remember[{i}]", "must be text")
    for i, m in enumerate(need_list(t, "codeMap", "root", 3)):
        w = f"codeMap[{i}]"
        if not isinstance(m, dict) or not m.get("task"):
            err(w, '"task" is required (phrase it as "Where is ...?" / what you want to do)')
            continue
        check_paths(m.get("paths", []), w, repo, verify)
        if not m.get("paths"):
            err(w, '"paths" is required')
    for key, a, b in (("behaviors", "when", "then"), ("invariants", "rule", "why"), ("crossCutting", "topic", "how")):
        for i, x in enumerate(need_list(t, key, "root")):
            w = f"{key}[{i}]"
            if not isinstance(x, dict) or not x.get(a) or not x.get(b):
                err(w, f'needs "{a}" and "{b}"')
                continue
            check_cites(x.get("cites"), w, repo, verify, required=True)
    for i, g in enumerate(need_list(t, "glossary", "root")):
        if not isinstance(g, dict) or not g.get("term") or not g.get("meaning"):
            err(f"glossary[{i}]", 'needs "term" and "meaning"')
    fc = t.get("firstChange")
    if fc is not None:
        if not isinstance(fc, dict):
            err("firstChange", "must be an object")
        else:
            check_paths(fc.get("openFirst", []), "firstChange.openFirst", repo, verify)
            for i, c in enumerate(fc.get("commands", []) or []):
                if not isinstance(c, dict) or not c.get("cmd") or not c.get("does"):
                    err(f"firstChange.commands[{i}]", 'needs "cmd" and "does"')
    for i, q in enumerate(need_list(t, "quiz", "root", 4, 16)):
        w = f"quiz[{i}]"
        if not isinstance(q, dict) or not q.get("q"):
            err(w, '"q" is required')
            continue
        ch = q.get("choices")
        if not isinstance(ch, list) or not 3 <= len(ch) <= 4 or not all(isinstance(x, str) and x for x in ch):
            err(w, '"choices" must be 3 or 4 non-empty strings')
            continue
        if not isinstance(q.get("answer"), int) or not 0 <= q["answer"] < len(ch):
            err(w, f'"answer" must be the 0-based index of the correct choice (0..{len(ch) - 1})')
        if not q.get("why"):
            err(w, '"why" is required: explain why the answer is right and when a wrong choice would be true')
        lens = [len(x) for x in ch]
        if isinstance(q.get("answer"), int) and 0 <= q["answer"] < len(ch):
            if lens[q["answer"]] == max(lens) and max(lens) > 1.6 * sorted(lens)[-2]:
                warn(w, "the correct choice is much longer than the others; even out the lengths")
        check_cites(q.get("cites"), w, repo, verify, required=True)
    answers = [q.get("answer") for q in t.get("quiz", []) if isinstance(q, dict)]
    if len(answers) >= 4 and len(set(answers)) == 1:
        err("quiz", "every correct answer is at the same position; spread them out")
    LENSES = ("design", "bugs", "gaps", "performance", "observability", "amplification")
    asm = t.get("assessment")
    if not isinstance(asm, dict):
        err("root", '"assessment" is required: {"lenses": [...six...], "findings": [...]} (see references/assessment.md)')
    else:
        status = {}
        for i, l in enumerate(need_list(asm, "lenses", "assessment", 6, 6)):
            w = f"assessment.lenses[{i}]"
            if not isinstance(l, dict) or l.get("lens") not in LENSES:
                err(w, f'"lens" must be one of {list(LENSES)}')
                continue
            if l["lens"] in status:
                err(w, f'duplicate lens "{l["lens"]}"')
            if l.get("status") not in ("checked", "partial", "not-checked"):
                err(w, '"status" must be "checked", "partial", or "not-checked"')
            if not l.get("summary"):
                err(w, '"summary" is required: a one-line verdict, or the reason it was not checked')
            status[l["lens"]] = l.get("status")
        missing = [x for x in LENSES if x not in status]
        if missing:
            err("assessment.lenses", f"missing lens entries: {missing}")
        for i, f in enumerate(need_list(asm, "findings", "assessment")):
            w = f"assessment.findings[{i}]"
            if not isinstance(f, dict):
                err(w, "must be an object")
                continue
            if f.get("lens") not in LENSES:
                err(w, f'"lens" must be one of {list(LENSES)}')
            elif status.get(f["lens"]) == "not-checked":
                err(w, f'lens "{f["lens"]}" is marked not-checked but has a finding; set its status to partial or checked')
            if f.get("severity") not in ("high", "medium", "low"):
                err(w, '"severity" must be "high", "medium", or "low"')
            if f.get("confidence") not in ("confirmed", "likely", "suspected"):
                err(w, '"confidence" must be "confirmed", "likely", or "suspected"')
            if len(str(f.get("userImpact") or "").strip()) < 20:
                err(w, '"userImpact" is required: one concrete scene from the user\'s seat (who, what they did, what they see, what it costs them). If the end user never notices, say who does')
            for k in ("title", "what", "impact", "fix"):
                if not f.get(k):
                    err(w, f'"{k}" is required')
            check_cites(f.get("cites"), w, repo, verify, required=True)
    stack = t.get("stack")
    if not isinstance(stack, list) or not stack:
        (err if REQUIRE_NEW else warn)("root", '"stack" is missing: list the technologies a newcomer must know (see references/deep-dives.md)')
    for i, x in enumerate(stack or []):
        w = f"stack[{i}]"
        if not isinstance(x, dict) or not x.get("name") or not x.get("what") or not x.get("here"):
            err(w, 'needs "name", "what" (what the technology is), and "here" (what this repo uses it for)')
            continue
        if not isinstance(x.get("concepts", []), list):
            err(w, '"concepts" must be a list of strings')
        check_cites(x.get("cites"), w, repo, verify, required=True)
    decs = t.get("decisions")
    if not isinstance(decs, list) or not decs:
        (err if REQUIRE_NEW else warn)("root", '"decisions" is missing: record the main design choices with their alternatives')
    for i, x in enumerate(decs or []):
        w = f"decisions[{i}]"
        if not isinstance(x, dict):
            err(w, "must be an object")
            continue
        for k in ("decision", "chosen", "why"):
            if not x.get(k):
                err(w, f'"{k}" is required')
        if x.get("basis") not in ("stated", "inferred"):
            err(w, '"basis" must be "stated" (the repo says why) or "inferred" (your reasoning)')
        if x.get("basis") == "stated":
            if not isinstance(x.get("whyCite"), dict):
                err(w, '"basis" is "stated", so "whyCite" is required: cite the repo text that gives the reason. If the repo only describes the feature, use "inferred"')
            else:
                check_cites([x["whyCite"]], w + ".whyCite", repo, verify, required=True)
        alts = x.get("alternatives")
        if not isinstance(alts, list) or not 1 <= len(alts) <= 4:
            err(w, '"alternatives" needs 1 to 4 {"option", "tradeoff"}')
        else:
            for j, al in enumerate(alts):
                if not isinstance(al, dict) or not al.get("option") or not al.get("tradeoff"):
                    err(f"{w}.alternatives[{j}]", 'needs "option" and "tradeoff"')
        check_cites(x.get("cites"), w, repo, verify, required=True)
    seen_topics = set()
    for i, x in enumerate(need_list(t, "deepDives", "root")):
        w = f"deepDives[{i}]"
        if not isinstance(x, dict) or not x.get("topic"):
            err(w, '"topic" is required')
            continue
        if x["topic"] in seen_topics:
            err(w, f'duplicate topic "{x["topic"]}"; extend the existing deep dive instead')
        seen_topics.add(x["topic"])
        need_text(x, "summary", w, all_levels=True)
        gb = x.get("generalBasis")
        srcs = x.get("sources") or []
        if gb not in ("checked", "memory"):
            err(w, '"generalBasis" must be "checked" (you read the sources listed in "sources") or "memory" (written from memory)')
        if not isinstance(srcs, list) or any(not isinstance(z, dict) or not z.get("title") or not (z.get("url") or z.get("path")) for z in srcs):
            err(w, '"sources" must be a list of {"title", "url"} or {"title", "path"}')
            srcs = []
        if gb == "checked" and not srcs:
            err(w, '"generalBasis" is "checked" but "sources" is empty; list what you read, or use "memory"')
        for z in srcs:
            if z.get("url") and not re.match(r"https?://", str(z["url"])):
                err(w, f'source url must start with http:// or https://: {z["url"]}')
            if z.get("path") and verify and not os.path.exists(os.path.join(repo, z["path"])):
                err(w, f'source path does not exist in the repo: {z["path"]}')
        gen = x.get("general")
        if not isinstance(gen, list) or not gen:
            err(w, '"general" needs at least one {"title", "text"}: how the technology works, from zero')
        for j, gi in enumerate(gen if isinstance(gen, list) else []):
            if not isinstance(gi, dict) or not gi.get("title") or not gi.get("text"):
                err(f"{w}.general[{j}]", 'needs "title" and "text"')
        inr = x.get("inRepo")
        if not isinstance(inr, list) or not inr:
            err(w, '"inRepo" needs at least one {"title", "text", "cites"}: how THIS repo uses it')
        for j, ri in enumerate(inr if isinstance(inr, list) else []):
            if not isinstance(ri, dict) or not ri.get("title") or not ri.get("text"):
                err(f"{w}.inRepo[{j}]", 'needs "title" and "text"')
                continue
            check_cites(ri.get("cites"), f"{w}.inRepo[{j}]", repo, verify, required=True)
        for j, pi in enumerate(x.get("pitfalls") or []):
            if not isinstance(pi, dict) or not pi.get("text"):
                err(f"{w}.pitfalls[{j}]", 'needs "text" (and "cites" when it points at this repo)')
            else:
                check_cites(pi.get("cites"), f"{w}.pitfalls[{j}]", repo, verify, required=False)
        for j, ci in enumerate(x.get("check") or []):
            if not isinstance(ci, dict) or not ci.get("q") or not ci.get("a"):
                err(f"{w}.check[{j}]", 'needs "q" and "a"')
    if not isinstance(t.get("unread"), list):
        err("root", '"unread" is required: list what you skimmed or did not read (use [] only if you read everything)')

    blob = json.dumps(t, ensure_ascii=False)
    for pat, name in ((r"AKIA[0-9A-Z]{16}", "AWS access key"), (r"gh[pousr]_[A-Za-z0-9]{30,}", "GitHub token"),
                      (r"sk-[A-Za-z0-9_\-]{24,}", "API key"), (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
                      (r"xox[baprs]-[A-Za-z0-9-]{10,}", "Slack token")):
        if re.search(pat, blob):
            err("root", f"looks like a {name} was copied into the tour; remove it")


def pick(v, level="ste"):
    if isinstance(v, str):
        return v
    if isinstance(v, dict):
        for k in (level, "ste", "deep", "eli5"):
            if v.get(k):
                return v[k]
    return ""


def cite_str(cites):
    out = []
    for c in cites or []:
        s = c["file"] + (f":{c['line']}" if c.get("line") else "")
        out.append(f"`{s}`")
    return " ".join(out)


def to_markdown(t):
    m = t.get("meta", {})
    L = [f"# {m.get('name', 'Tour')}", "", f"> {pick(t['oneLiner'])}", ""]
    if m.get("focus"):
        L += [f"Focus: {m['focus']}", ""]
    if m.get("commit"):
        L += [f"Source: {m.get('source', '')} @ `{m['commit']}`", ""]
    L += ["## In plain words", "", pick(t["oneLiner"], "eli5"), ""]
    an = t.get("analogy")
    if an:
        L += [f"**{an.get('title', '')}**", "", "| Part | Is like |", "|---|---|"]
        L += [f"| {p.get('part', '')} | {p.get('like', '')} |" for p in an.get("pairs", [])] + [""]
    L += ["## Components", "", "| Component | Role | Where |", "|---|---|---|"]
    for c in t["components"]:
        L.append(f"| **{c['name']}** | {pick(c['role'])} | {', '.join('`' + p + '`' for p in c['paths'])} |")
    L += ["", "## Flows", ""]
    names = {c["id"]: c["name"] for c in t["components"]}
    for e in t.get("edges", []):
        L.append(f"- {names.get(e['from'])} → {names.get(e['to'])}: {e['label']}")
    for tr in t["traces"]:
        L += ["", f"## Trace: {tr['title']}", "", tr["scenario"], ""]
        for i, s in enumerate(tr["steps"], 1):
            L.append(f"{i}. **{s['title']}** ({names.get(s['component'])}) — {pick(s['text'], 'deep')} {cite_str(s.get('cites'))}")
    L += ["", "## Remember", ""] + [f"- {pick(r)}" for r in t.get("remember", [])]
    L += ["", "## Code map", "", "| I want to… | Look at | Note |", "|---|---|---|"]
    for x in t.get("codeMap", []):
        L.append(f"| {x['task']} | {', '.join('`' + p + '`' for p in x['paths'])} | {x.get('note', '')} |")
    for key, title, a, b in (("behaviors", "Behaviors", "when", "then"), ("invariants", "Invariants", "rule", "why"),
                             ("crossCutting", "Cross-cutting concerns", "topic", "how")):
        if t.get(key):
            L += ["", f"## {title}", ""]
            L += [f"- **{x[a]}** — {x[b]} {cite_str(x.get('cites'))}" for x in t[key]]
    if t.get("glossary"):
        L += ["", "## Glossary", ""] + [f"- **{g['term']}**: {g['meaning']}" for g in t["glossary"]]
    fc = t.get("firstChange")
    if fc:
        L += ["", "## Your first change", ""]
        L += [f"- Open first: `{p}`" for p in fc.get("openFirst", [])]
        L += [f"- `{c['cmd']}` — {c['does']}" for c in fc.get("commands", [])]
        L += [f"- Gotcha: {g}" for g in fc.get("gotchas", [])]
    if t.get("stack"):
        L += ["", "## Stack", "", "| Technology | What it is | Used here for | Concepts |", "|---|---|---|---|"]
        L += [f"| **{x['name']}** | {x['what']} | {x['here']} {cite_str(x.get('cites'))} | {', '.join(x.get('concepts', []))} |" for x in t["stack"]]
    for x in t.get("decisions") or []:
        L += ["", f"### Decision: {x['decision']}", "", f"- Chosen: {x['chosen']} {cite_str(x.get('cites'))}",
              f"- Why ({x['basis']}): {x['why']} {cite_str([x['whyCite']]) if x.get('whyCite') else ''}"]
        L += [f"- Alternative: **{al['option']}** — {al['tradeoff']}" for al in x.get("alternatives", [])]
        if x.get("switchWhen"):
            L.append(f"- Switch when: {x['switchWhen']}")
    for x in t.get("deepDives") or []:
        L += ["", f"## Deep dive: {x['topic']}", "", pick(x["summary"], "deep"), "", "**General knowledge (not from this repo)** — " + ("checked against: " + ", ".join(z.get("url") or z.get("path") for z in x.get("sources", [])) if x.get("generalBasis") == "checked" else "from memory, not checked against documentation"), ""]
        L += [f"- **{g['title']}**: {g['text']}" for g in x.get("general", [])]
        L += ["", "**In this repo**", ""] + [f"- **{r['title']}**: {r['text']} {cite_str(r.get('cites'))}" for r in x.get("inRepo", [])]
        if x.get("pitfalls"):
            L += ["", "**Pitfalls**", ""] + [f"- {pf['text']} {cite_str(pf.get('cites'))}" for pf in x["pitfalls"]]
        if x.get("check"):
            L += ["", "**Check yourself**", ""] + [f"- {c['q']} → {c['a']}" for c in x["check"]]
    asm = t.get("assessment")
    if asm:
        L += ["", "## Assessment", "", "| Lens | Status | Verdict |", "|---|---|---|"]
        L += [f"| {l['lens']} | {l['status']} | {l['summary']} |" for l in asm.get("lenses", [])]
        rank = {"high": 0, "medium": 1, "low": 2}
        for f in sorted(asm.get("findings", []), key=lambda x: rank.get(x.get("severity"), 3)):
            L += ["", f"### [{f['severity']} · {f['lens']} · {f['confidence']}] {f['title']}", "",
                  f"- What: {f['what']} {cite_str(f.get('cites'))}", f"- Impact: {f['impact']}", f"- For the user: {f.get('userImpact', '')}", f"- Fix: {f['fix']}"]
    L += ["", "## Not read", ""] + ([f"- {u}" for u in t.get("unread", [])] or ["- (everything in scope was read)"])
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tour")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--font", choices=("local", "cdn", "embed"), default="local",
                    help="local: installed Pretendard, else system font (default). cdn: load Pretendard from jsDelivr "
                         "when online. embed: put the font inside the HTML (+2.7 MB)")
    ap.add_argument("--no-verify", action="store_true", help="skip checks against repo files")
    a = ap.parse_args()
    try:
        with open(a.tour, "r", encoding="utf-8") as f:
            t = json.load(f)
    except json.JSONDecodeError as e:
        sys.exit(f"INVALID JSON at line {e.lineno} column {e.colno}: {e.msg}\n"
                 "Fix: escape double quotes inside strings as \\\" and newlines as \\n; no trailing commas.")
    repo = os.path.abspath(a.repo)
    validate(t, repo, not a.no_verify)
    for i, w in enumerate(warnings, 1):
        print(f"warning {i}: {w}")
    if errors:
        print(f"\nFAILED: {len(errors)} error(s). Fix tour.json and run again.")
        for i, e in enumerate(errors, 1):
            print(f"  {i}. {e}")
        sys.exit(1)
    print(f"OK: structure valid, citations {'not checked (--no-verify)' if a.no_verify else 'verified against ' + repo}")
    if a.check_only:
        return
    out = a.out or os.path.dirname(os.path.abspath(a.tour))
    os.makedirs(out, exist_ok=True)
    with open(TEMPLATE, "r", encoding="utf-8") as f:
        html = f.read()
    if MARK not in html:
        sys.exit("template marker not found; the template file is damaged")
    if a.font == "embed" and os.path.isfile(FONT):
        import base64
        with open(FONT, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        html = html.replace(FONT_MARK, '@font-face{font-family:"Pretendard Variable";font-weight:45 920;font-style:normal;'
                            'font-display:swap;src:url(data:font/woff2;base64,' + b64 + ') format("woff2-variations")}', 1)
        print("font: Pretendard embedded (+2.7 MB)")
    if a.font == "cdn":
        # Non-blocking: if the CDN is unreachable the page still renders at once with the fallback font.
        html = html.replace("</head>", '<link rel="stylesheet" media="print" onload="this.media=\'all\'" href="https://cdn.jsdelivr.net/'
                            'gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">\n</head>', 1)
        print("font: Pretendard from jsDelivr (falls back to the system font when offline)")
    data = json.dumps(t, ensure_ascii=False).replace("</", "<\\/")
    with open(os.path.join(out, "tour.html"), "w", encoding="utf-8") as f:
        f.write(html.replace(MARK, data, 1))
    with open(os.path.join(out, "TOUR.md"), "w", encoding="utf-8") as f:
        f.write(to_markdown(t))
    print(f"built: {os.path.join(out, 'tour.html')}\nbuilt: {os.path.join(out, 'TOUR.md')}")


if __name__ == "__main__":
    main()
