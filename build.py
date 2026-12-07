import json, os, re, subprocess, sys
import yaml
from markdown_it import MarkdownIt

sys.path.insert(0, os.path.dirname(__file__))
from data import REPOS, NODES, COLUMNS, EDGES, KIND, PHASES, RUNS, UNIQUE, SOURCES, QUOTES, VOICES, MEET, NODE_QUOTES, ARTIFACTS, LOOPS
from urllib.parse import quote as urlquote

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src") + "/"
OUT = os.path.join(HERE, "site") + "/"
os.makedirs(OUT, exist_ok=True)

md = MarkdownIt("commonmark", {"html": False, "linkify": False}).enable("table")

# Skill-name tokens per author, used to turn mentions inside rendered files into links.
TOKENS = {
    "pstack": {
        "poteto-mode": "p_mode", "Feature": "p_feature", "how": "p_how", "architect": "p_arch",
        "arena": "ps_arena_impl", "interrogate": "p_interrogate", "show-me-your-work": "p_smyw",
        "Opening a PR": "p_openpr", "opening-a-pr": "p_openpr", "deslop": "p_deslop", "/deslop": "p_deslop",
        "no-comments": "p_nocomments", "technical-writing": "p_writing", "/technical-writing": "p_writing",
        "unslop": "p_writing", "/unslop": "p_writing", "Babysit": "p_babysit", "Shipping": "p_ship",
        "reflect": "p_reflect", "poteto-agent": "ps_agent", "Comment Sicko": "ps_sicko",
        "comment-sicko": "ps_sicko", "principle-model-the-domain": "p_impl",
        "principle-sequence-verifiable-units": "p_verify", "sequence-verifiable-units": "p_verify",
        "Prove It Works": "p_verify",
    },
    "pocock": {
        "grill-with-docs": "m_grill", "grilling": "m_grilling", "domain-modeling": "m_domain",
        "to-spec": "m_spec", "/to-spec": "m_spec", "to-tickets": "m_tickets", "/to-tickets": "m_tickets",
        "implement": "m_impl", "implement-spec": "m_implspec", "tdd": "m_tdd", "code-review": "m_review",
        "pr": "m_pr", "/handoff": "m_handoff", "handoff": "m_handoff", "retro": "m_retro",
        "implementer subagent": "ms_impl",
    },
    "osmani": {
        "using-agent-skills": "a_meta", "spec-driven-development": "a_spec", "interview-me": "a_interview",
        "planning-and-task-breakdown": "a_plan", "incremental-implementation": "a_build",
        "test-driven-development": "a_tdd", "api-and-interface-design": "a_helpers",
        "frontend-ui-engineering": "a_helpers", "context-engineering": "a_helpers",
        "code-review-and-quality": "a_review", "code-simplification": "a_simplify",
        "git-workflow-and-versioning": "a_git", "documentation-and-adrs": "a_adr",
        "shipping-and-launch": "a_launch", "code-reviewer": "as_cr", "security-auditor": "as_sec",
        "test-engineer": "as_test", "agent-skills:planning-and-task-breakdown": "a_plan",
        "agent-skills:spec-driven-development": "a_spec",
    },
    "gstack": {
        "office-hours": "g_office", "/office-hours": "g_office", "autoplan": "g_autoplan", "/autoplan": "g_autoplan",
        "plan-ceo-review": "g_planrev", "plan-eng-review": "g_planrev", "plan-design-review": "g_planrev",
        "plan-devex-review": "g_planrev", "build-check": "g_buildcheck", "/build-check": "g_buildcheck",
        "review": "g_review", "/review": "g_review", "qa": "g_qa", "/qa": "g_qa", "gstack-ship": "g_ship",
        "/gstack-ship": "g_ship", "land-and-deploy": "g_land", "/land-and-deploy": "g_land", "retro": "g_retro",
        "/retro": "g_retro", "learn": "g_learn", "/learn": "g_learn", "careful": "g_hooks", "/careful": "g_hooks",
    },
    "speckit": {c: f"s_{c}" for c in ("constitution", "specify", "clarify", "checklist", "plan", "tasks", "analyze", "implement", "converge")}
               | {f"/speckit-{c}": f"s_{c}" for c in ("constitution", "specify", "clarify", "checklist", "plan", "tasks", "analyze", "implement", "converge")},
    "bmad": {"bmad-build": "b_build", "bmad-agent-analyst": "b_mary", "bmad-agent-pm": "b_john", "bmad-agent-po": "b_spec",
             "bmad-agent-ux-designer": "b_sally", "bmad-agent-architect": "b_winston", "bmad-facilitate": "b_facilitate",
             "bmad-retrospective": "b_retro"},
}

def split_fm(text):
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            raw = text[4:end]
            try:
                fm = yaml.safe_load(raw) or {}
            except Exception:
                fm = {"_raw": raw}
            return fm, text[end + 4:].lstrip("\n")
    return {}, text

def head_commit(prefix):
    repo = SRC + prefix
    sha = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"]).decode().strip()
    date = subprocess.check_output(["git", "-C", repo, "log", "-1", "--format=%cs", "--", "."]).decode().strip()  # "." so a subfolder gets its own date
    return sha, date

SHAS = {k: head_commit(r["prefix"]) for k, r in REPOS.items()}
RAW = {}
files = {}
for n in NODES.values():
    for p in n["files"]:
        if p in files:
            continue
        text = open(SRC + p, encoding="utf-8").read()
        RAW[p] = text
        author = n["author"]
        prefix = REPOS[author]["prefix"]
        rel = p[len(prefix):]
        is_md = p.endswith(".md")
        if is_md:
            fm, body = split_fm(text)
            html = md.render(body)
        else:
            fm, body = {}, text
            html = "<pre><code>" + (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")) + "</code></pre>"
        fm_out = {}
        for k, v in fm.items():
            if k in ("metadata",):
                continue
            fm_out[k] = v if isinstance(v, (str, bool, int)) else json.dumps(v)
        files[p] = {
            "rel": rel,
            "url": f"https://github.com/{REPOS[author]['repo']}/blob/{SHAS[author][0]}/{REPOS[author].get('subdir', '')}{rel}",
            "fm": fm_out,
            "html": html,
            "lines": text.count("\n") + 1,
            "sys": author,
        }

def author_of(path):
    return next(k for k, r in REPOS.items() if path.startswith(r["prefix"]))

def raw(path):
    if path not in RAW:
        RAW[path] = open(SRC + path, encoding="utf-8").read()
    return RAW[path]

# Node kind, and whether its skill allows model invocation (read from frontmatter; used for checks) rather than typed by hand.
for nid, n in NODES.items():
    kind = KIND.get(nid) or {"sub": "agent", "outcome": "outcome"}.get(n["trigger"], "skill")
    menu = None
    if kind == "skill":
        skills = [p for p in n["files"] if p.endswith("SKILL.md")]
        assert skills, f"{nid}: kind skill needs a SKILL.md"
        off = [split_fm(raw(p))[0].get("disable-model-invocation") is True for p in skills]
        menu = "off" if all(off) else "on" if not any(off) else "mixed"
    n["kind"], n["menu"] = kind, menu

def cite(path, quote):
    """Find quote in path (whitespace-insensitive); return a pinned GitHub link to its line."""
    text = raw(path)
    idx = text.find(quote)
    if idx == -1:
        m = re.search(r"\s+".join(re.escape(w) for w in quote.split()), text)
        assert m, f"quote not found in {path}: {quote!r}"
        idx = m.start()
    line = text.count("\n", 0, idx) + 1
    a = author_of(path)
    rel = path[len(REPOS[a]["prefix"]):]
    return dict(file=rel, text=quote, line=line,
                url=f"https://github.com/{REPOS[a]['repo']}/blob/{SHAS[a][0]}/{REPOS[a].get('subdir', '')}{rel}#L{line}")

# Evidence: every quoted line must be in its file. Record the line for a pinned GitHub link.
edges = []
for e in EDGES:
    assert e["f"] in NODES and e["t"] in NODES, e
    out = dict(e)
    if e["q"]:
        out["q"] = cite(*e["q"])
    t = NODES[e["t"]]
    if e["via"] == "desc":
        assert t["menu"] != "off", f"{e['f']}->{e['t']}: a skill with disable-model-invocation can't be invoked from its description"
    edges.append(out)

repos = {}
for k, r in REPOS.items():
    sha, date = SHAS[k]
    sha = sha[:7]
    lic = open(SRC + r["prefix"] + "LICENSE", encoding="utf-8").read()
    repos[k] = {**{x: r[x] for x in ("name", "author", "repo", "model", "summary")}, "label": r["repo"] + ("/" + r["subdir"].rstrip("/") if r.get("subdir") else ""),
                "home": f"https://github.com/{r['repo']}" + (f"/tree/main/{r['subdir'].rstrip('/')}" if r.get("subdir") else ""), "sha": sha, "date": date, "license": lic,
                "on": r.get("default_on", True)}

# Authors' quotes: re-check each against its local transcript when research/transcripts/ exists.
sys.path.insert(0, os.path.join(HERE, "research"))
from find_quote import find as find_quote
TX = os.path.join(HERE, "research", "transcripts")
checked = 0
quotes = {}
for qid, (src, text, t) in QUOTES.items():
    S = SOURCES[src]
    path = os.path.join(TX, S["file"])
    if os.path.exists(path):
        hit = find_quote(path, text)
        assert hit, f"quote {qid} not found in {S['file']}: {text!r}"
        t = hit["t"] if hit["t"] is not None else t
        checked += 1
    if S.get("yt"):
        url = f"https://www.youtube.com/watch?v={S['yt']}" + (f"&t={t}s" if t else "")
    else:  # a text fragment link jumps to the quote in most browsers
        url = S["url"] + "#:~:text=" + urlquote(" ".join(text.split()[:8])).replace("-", "%2D")
    quotes[qid] = dict(src=src, text=text, t=t, url=url)
for v in VOICES.values():
    for _, q in v["beliefs"] + ([v["note"]] if v.get("note") else []) + [(None, v["thesis"])]:
        assert q in QUOTES, q
for _, row in MEET:
    assert set(row) <= set(REPOS), row
    assert all(q in QUOTES for q in row.values())
for k, toks in TOKENS.items():
    for t, nid in toks.items():
        assert nid in NODES, f"token {t} -> unknown step {nid}"
for nid, qs in NODE_QUOTES.items():
    assert nid in NODES and all(q in QUOTES for q in qs), nid
    assert all(SOURCES[QUOTES[q][0]]["sys"] == NODES[nid]["author"] for q in qs), f"{nid}: quote from another author"
if not os.path.isdir(TX):
    print("note: research/transcripts/ missing, author quotes not re-checked")

# Artifacts: writers and readers must be steps of the same system; every quote is checked.
WHERE = {"repo", "tracker", "pr", "outside", "session"}
KINDS = {"intent", "plan", "decisions", "review", "pr", "lessons", "other"}
arts = {}
for aid, a in ARTIFACTS.items():
    assert a["where"] in WHERE and a["kind"] in KINDS, aid
    assert a["q"], f"artifact {aid} needs a quote"
    for n in a["writers"] + a["readers"]:
        assert n in NODES and NODES[n]["author"] == a["sys"], f"artifact {aid}: bad step {n}"
    arts[aid] = dict(a, q=[cite(*q) for q in a["q"]])
loops = []
for l in LOOPS:
    assert all(n in NODES and NODES[n]["author"] == l["sys"] for n in l["nodes"]), l
    loops.append(dict(l, q=cite(*l["q"]) if l["q"] else None))

data = {
    "repos": repos,
    "phases": [dict(id=a, name=b, hint=c) for a, b, c in PHASES],
    "nodes": NODES,
    "columns": COLUMNS,
    "edges": edges,
    "unique": {k: [dict(title=t, text=x, q=cite(*q)) for t, x, q in v] for k, v in UNIQUE.items()},
    "runs": {k: [dict(id=a, text=b) for a, b in v] for k, v in RUNS.items()},
    "voices": {"sources": SOURCES, "quotes": quotes, "authors": {k: dict(v, beliefs=[list(b) for b in v["beliefs"]]) for k, v in VOICES.items()},
               "meet": [dict(q=q, row=r) for q, r in MEET], "nodes": NODE_QUOTES},
    "artifacts": arts,
    "loops": loops,
    "files": {p: {k: v for k, v in f.items() if k != "html"} for p, f in files.items()},
    "tokens": TOKENS,
}
placed = [i for c in COLUMNS.values() for rows in c.values() for row in rows for i in row if i]
assert sorted(placed) == sorted(NODES), set(placed) ^ set(NODES)
assert all(set(c) <= {p[0] for p in PHASES} for c in COLUMNS.values())
assert set(UNIQUE) == set(REPOS) == set(COLUMNS) == set(RUNS), "every system needs columns, a run and a unique section"
for k, run in RUNS.items():
    for nid, _ in run:
        assert NODES[nid]["author"] == k, nid

s = json.dumps(data, ensure_ascii=False)
open(OUT + "data.json", "w", encoding="utf-8").write(s)
# Rendered files, one bundle per system, loaded by the page only when that system is shown.
os.makedirs(OUT + "files", exist_ok=True)
for k in REPOS:
    bundle = {p: f["html"] for p, f in files.items() if f["sys"] == k}
    b = json.dumps(bundle, ensure_ascii=False)
    open(OUT + f"files/{k}.json", "w", encoding="utf-8").write(b)
    print(f"files/{k}.json", len(b) // 1024, "KB,", len(bundle), "files")
print("data.json", len(s) // 1024, "KB,", len(files), "files,", len(NODES), "nodes,", len(edges), "edges,",
      sum(1 for e in edges if e["q"]), "wire quotes checked,", checked, "of", len(QUOTES), "author quotes checked,", len(arts), "artifacts,", len(loops), "loops")
