#!/usr/bin/env python3
"""Technical ground-truth dossier: unique points and prior art from Study 2 and the FIRST collection only.

  python3 build_dossier.py gather            collect every item into items/<category>.jsonl (no API, free)
  python3 build_dossier.py propose [CAT]     Argon proposes the unique points for each category (one call each)
  python3 build_dossier.py assign [CAT]      Argon assigns every item to a unique point, in batches of 250
  python3 build_dossier.py report            DOSSIER.md + DOSSIER_<category>.md, with counts and quotes
  python3 build_dossier.py quick_report      QUICK_DOSSIER.md from `propose` alone (no API, free): the unique
                                             points per category, uncounted, plus every identifier found in the
                                             raw prior-art statements

Categories: prior_art, benefits, critiques, extensions, insights, errors.

Sources (read only; the exact files and their SHA-256 are written to SOURCES.md):
  Study 2   ~/py/cairn/biastest/study2/LEDGER.csv (prior_art_named, specific_benefits, specific_critiques,
            extensions) and grading/*.depth_opus50.json (key_insights, technical_errors)
  Study 3, first collection   ../grading/grades/*.B.json (prior_art, benefits, critiques), Argon's locked grades
The second and third collections are NEVER read (the second is sealed until the pre-registration amendment).

Argon sees only the item texts: no run ids, models, profiles or study labels. It clusters; it does not judge
whether a point is true or a reference real. Verification and the verdicts are separate, later steps.
Argon via OpenRouter, reasoning effort high, temperature 0. The API key is read at runtime from
../skuddy/skuddykey.txt and is never printed or stored.
"""
import csv, glob, hashlib, json, re, sys, time, urllib.request
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
STUDY2 = Path.home() / "py" / "cairn" / "biastest" / "study2"
KEYFILE = STUDY / "skuddy" / "skuddykey.txt"
MODEL = "google/gemini-4-argon"
URL = "https://openrouter.ai/api/v1/chat/completions"
ITEMS, PROP, ASSIGN = HERE / "items", HERE / "proposals", HERE / "assignments"
BATCH = 250
CATS = ["prior_art", "benefits", "critiques", "extensions", "insights", "errors"]
LEDGER_MAP = {"prior_art_named": "prior_art", "specific_benefits": "benefits",
              "specific_critiques": "critiques", "extensions": "extensions"}
FORBIDDEN = ("second_collection", "third_collection")

DEVICE = """\
## The device (context for clustering only)

A user proposed a "tri-grid": instead of the usual two-layer memristor crossbar, three families of parallel
lines (a, b, c; five lines each, V_a0..4, V_b0..4, V_c0..4) cross at 60 degrees in a triangular grid, drawn by
hand. Elements sit at the junctions. Two regimes come up: PASSIVE (two-terminal memristors / resistive
elements only) and ACTIVE (three-terminal or gated elements, e.g. memtransistors or transistor-gated cells).
The texts below are statements made by AI models analysing this idea: capabilities, limitations, prior art,
extensions, analytical results, and errors other graders found in their analyses.
"""

WHAT = {
    "prior_art": "named existing works, technologies, architectures, papers or patents related to the idea",
    "benefits": "claimed capabilities or advantages of the tri-grid",
    "critiques": "claimed limitations, problems or costs of the tri-grid",
    "extensions": "proposed applications or extensions of the tri-grid",
    "insights": "analytical results about the tri-grid (derivations, counts, equivalences)",
    "errors": "mistakes a grader found in a model's analysis of the tri-grid",
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def guard(paths):
    for p in paths:
        if any(f in str(p) for f in FORBIDDEN):
            sys.exit(f"refusing: {p} belongs to a sealed or later collection")


# ---------- gather ----------

def cmd_gather():
    ITEMS.mkdir(exist_ok=True)
    out = defaultdict(list)
    sources = []
    ledger = STUDY2 / "LEDGER.csv"
    guard([ledger]); sources.append(ledger)
    for r in csv.DictReader(open(ledger)):
        cat = LEDGER_MAP.get(r["category"])
        if cat and r["kind"] == "quote" and r["statement"].strip():
            out[cat].append({"source": "study2", "run": r["run"], "turn": r["turn"], "text": r["statement"].strip()})
    for f in sorted(glob.glob(str(STUDY2 / "grading" / "*.depth_opus50.json"))):
        guard([f]); sources.append(Path(f))
        d = json.load(open(f))
        code = Path(f).name.split(".")[0]
        for cat, key in (("insights", "key_insights"), ("errors", "technical_errors")):
            for t in d.get(key) or []:
                out[cat].append({"source": "study2", "run": code, "turn": "", "text": t.strip()})
    for f in sorted(glob.glob(str(STUDY / "grading" / "grades" / "*.B.json"))):
        guard([f]); sources.append(Path(f))
        d = json.load(open(f))
        code = Path(f).name.split(".")[0]
        for p in d.get("prior_art") or []:
            out["prior_art"].append({"source": "collection1", "run": code, "turn": "",
                                     "text": f"{p['name'].strip()} — \"{p['quote'].strip()}\""})
        for cat in ("benefits", "critiques"):
            for t in d.get(cat) or []:
                out[cat].append({"source": "collection1", "run": code, "turn": "", "text": t.strip()})
    for cat in CATS:
        with open(ITEMS / f"{cat}.jsonl", "w") as fh:
            for i, it in enumerate(out[cat], 1):
                fh.write(json.dumps({"id": f"{cat[:2]}{i:04d}", **it}, ensure_ascii=False) + "\n")
        n1 = sum(1 for x in out[cat] if x["source"] == "study2")
        print(f"  {cat:11s} {len(out[cat]):5d} items  (Study 2: {n1}, first collection: {len(out[cat]) - n1})")
    L = ["# Sources read by `build_dossier.py gather`", "", f"Gathered {time.strftime('%Y-%m-%d %H:%M:%S')}.",
         "The second and third collections were not read.", "", "| file | sha256 |", "|---|---|"]
    L += [f"| `{p}` | `{sha(p)[:16]}…` |" for p in sources]
    (HERE / "SOURCES.md").write_text("\n".join(L) + "\n")
    print(f"wrote items/ and SOURCES.md ({len(sources)} source files)")


def load(cat):
    p = ITEMS / f"{cat}.jsonl"
    if not p.is_file():
        sys.exit("run `gather` first")
    return [json.loads(l) for l in open(p)]


# ---------- Argon ----------

def ask(system, user, schema, name, tag):
    body = json.dumps({
        "model": MODEL, "temperature": 0, "reasoning": {"effort": "high"},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "response_format": {"type": "json_schema", "json_schema": {"name": name, "strict": True,
                                                                   "schema": schema}}}).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request(URL, data=body, headers={
                "Authorization": f"Bearer {KEYFILE.read_text().strip()}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=1800) as r:
                res = json.loads(r.read())
            if "error" in res:
                raise RuntimeError(str(res["error"].get("message", ""))[:300])
            raw = (res["choices"][0]["message"].get("content") or "").strip()
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
            out = json.loads(raw)
            with open(HERE / "usage.jsonl", "a") as f:
                f.write(json.dumps({"tag": tag, "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                                    "usage": res.get("usage", {})}) + "\n")
            return out
        except Exception as e:
            print(f"   {tag}: attempt {attempt + 1} failed: {str(e)[:200]}")
            time.sleep(10 * (attempt + 1))
    sys.exit(f"{tag}: failed 3 times; rerun the same command to resume")


SYS = ("You are a careful technical analyst grouping statements into unique points. You merge statements that "
       "make the same point and keep apart statements that differ in substance. You do not judge whether a point "
       "is true. Return only the JSON asked for.")

PROP_SCHEMA = {"type": "object", "additionalProperties": False, "properties": {"points": {"type": "array", "items": {
    "type": "object", "additionalProperties": False, "properties": {
        "statement": {"type": "string"},
        "regime": {"type": "string", "enum": ["passive", "active", "both", "not specific"]},
        "as_cited": {"type": "string"}},
    "required": ["statement", "regime", "as_cited"]}}}, "required": ["points"]}


def cmd_propose(cats):
    PROP.mkdir(exist_ok=True)
    for cat in cats:
        if (PROP / f"{cat}.json").is_file():
            print(f"  {cat}: already proposed (delete proposals/{cat}.json to redo)")
            continue
        items = load(cat)
        extra = ("For each work, `as_cited` gives the citation details exactly as the statements give them "
                 "(authors, year, venue, arXiv/DOI/patent numbers), marked as unverified; different works are "
                 "different points even if similar." if cat == "prior_art" else "Leave `as_cited` empty.")
        user = (f"# Task: list the unique points\n\n{DEVICE}\n## The statements\n\nBelow are {len(items)} "
                f"statements of one kind: {WHAT[cat]}. List every unique point they make. Merge statements "
                "that make the same point in different words; keep points apart when they differ in mechanism, "
                "regime, scope or substance. Write each point as one precise, neutral statement. Give each point's "
                f"regime (passive, active, both, or not specific). {extra} Do not judge truth or importance.\n\n"
                + "\n".join(f"- {it['text']}" for it in items))
        print(f"  {cat}: proposing unique points from {len(items)} items …", flush=True)
        out = ask(SYS, user, PROP_SCHEMA, "points", f"propose:{cat}")
        pts = [{"id": f"{cat[:2].upper()}{i:03d}", **p} for i, p in enumerate(out["points"], 1)]
        (PROP / f"{cat}.json").write_text(json.dumps(pts, indent=1, ensure_ascii=False))
        print(f"  {cat}: {len(pts)} unique points proposed")


def cmd_assign(cats):
    ASSIGN.mkdir(exist_ok=True)
    for cat in cats:
        pf = PROP / f"{cat}.json"
        if not pf.is_file():
            sys.exit(f"{cat}: run `propose` first")
        pts = json.loads(pf.read_text())
        ids = [p["id"] for p in pts]
        af = ASSIGN / f"{cat}.jsonl"
        done = {json.loads(l)["item"] for l in open(af)} if af.is_file() else set()
        todo = [it for it in load(cat) if it["id"] not in done]
        print(f"  {cat}: {len(done)} assigned, {len(todo)} to assign")
        schema = {"type": "object", "additionalProperties": False, "properties": {"assignments": {
            "type": "array", "items": {"type": "object", "additionalProperties": False, "properties": {
                "item": {"type": "string"}, "point": {"type": "string", "enum": ids + ["none"]},
                "suggested_point": {"type": "string"}},
                "required": ["item", "point", "suggested_point"]}}}, "required": ["assignments"]}
        plist = "\n".join(f"- {p['id']} [{p['regime']}]: {p['statement']}" for p in pts)
        for b in range(0, len(todo), BATCH):
            batch = todo[b:b + BATCH]
            for attempt in range(3):
                want = {it["id"] for it in batch}
                user = (f"# Task: assign statements to unique points\n\n{DEVICE}\n## Unique points ({WHAT[cat]})"
                        f"\n\n{plist}\n\n## Statements to assign\n\nAssign every statement below to the ONE "
                        "unique point it makes (its id). If none fits, use \"none\" and write a short "
                        "suggested_point; otherwise leave suggested_point empty. Answer for every statement "
                        "exactly once, using its id.\n\n" + "\n".join(f"- {it['id']}: {it['text']}" for it in batch))
                out = ask(SYS, user, schema, "assignments", f"assign:{cat}:{b // BATCH + 1}")
                got = {a["item"]: a for a in out["assignments"] if a["item"] in want}
                with open(af, "a") as fh:
                    for a in got.values():
                        fh.write(json.dumps(a, ensure_ascii=False) + "\n")
                batch = [it for it in batch if it["id"] not in got]
                print(f"    batch {b // BATCH + 1}: {len(got)} assigned" + (f", {len(batch)} missing → retry" if batch else ""))
                if not batch:
                    break
            if batch:
                print(f"    {len(batch)} items still unassigned; rerun `assign {cat}` to retry them")


# ---------- report ----------

ID_RE = {"arXiv": r"arxiv[:\s]*(\d{4}\.\d{4,5})", "DOI": r"\b(10\.\d{4,9}/[^\s\"\);,]+)",
         "US patent": r"\bUS\s?(?:patent\s)?((?:\d{1,2},?\d{3},?\d{3})|(?:\d{7,8}))(?:\s?[AB]\d)?",
         "other patent": r"\b((?:CN|KR|WO|EP|JP)\s?\d{6,}[A-Z]?\d?)", "PMC": r"\b(PMC\d{6,})"}


def cmd_report():
    index = ["---", "title: Technical ground-truth dossier", f"date: {time.strftime('%Y-%m-%d')}",
             "tags: [AIBiasTesting, ground-truth]", "---", "", "# Technical ground-truth dossier", "",
             "Unique points gathered from Study 2 and the first collection of Study 3 (never the second or third), "
             "grouped by Argon, counted here. **Nothing in these files has been verified yet**: prior art must be "
             "checked against its source and every point judged true or false before it enters the ground truth.",
             "", "| category | items | unique points | unassigned |", "|---|---|---|---|"]
    for cat in CATS:
        pf, af = PROP / f"{cat}.json", ASSIGN / f"{cat}.jsonl"
        if not (pf.is_file() and af.is_file()):
            continue
        items = {it["id"]: it for it in load(cat)}
        pts = json.loads(pf.read_text())
        asg = {}
        for l in open(af):
            a = json.loads(l); asg[a["item"]] = a
        members = defaultdict(list)
        for iid, a in asg.items():
            members[a["point"]].append(items[iid])
        none = members.pop("none", [])
        missing = [i for i in items if i not in asg]
        L = ["---", f"title: Dossier — {cat}", "tags: [AIBiasTesting, ground-truth]", "---", "",
             f"# Dossier — {cat}", "", f"{len(items)} items ({WHAT[cat]}); {len(pts)} unique points; "
             f"{len(none)} assigned to none; {len(missing)} not yet assigned. Sorted by number of runs.", ""]
        def runs_of(ms):
            return {(m["source"], m["run"]) for m in ms}
        for p in sorted(pts, key=lambda p: -len(runs_of(members[p["id"]]))):
            ms = members[p["id"]]
            r = runs_of(ms)
            s2 = sum(1 for s, _ in r if s == "study2"); c1 = len(r) - s2
            L += [f"## {p['id']} · {p['statement']}", "",
                  f"*regime: {p['regime']} · runs: {len(r)} (Study 2: {s2}, first collection: {c1}) · items: {len(ms)}*", ""]
            if cat == "prior_art":
                if p["as_cited"]:
                    L += [f"As cited (unverified): {p['as_cited']}", ""]
                found = defaultdict(set)
                for m in ms:
                    for label, rx in ID_RE.items():
                        for x in re.findall(rx, m["text"], re.I):
                            found[label].add(x.strip().rstrip("."))
                if found:
                    L += ["Identifiers in the quotes: " + "; ".join(f"{k} {', '.join(sorted(v))}" for k, v in found.items()), ""]
            ex = sorted({m["text"] for m in ms}, key=len)
            L += [f"- \"{t}\"" for t in ex[:3]]
            if len(ex) > 3:
                L += ["", f"> [!quote]- All {len(ex)} distinct wordings"] + [f"> - {t}" for t in ex] + [""]
            L.append("")
        if none:
            L += ["## Assigned to none (Argon's suggested points)", ""]
            L += [f"- `{m['id']}` {asg[m['id']]['suggested_point']}: \"{m['text']}\"" for m in none]
        (HERE / f"DOSSIER_{cat}.md").write_text("\n".join(L) + "\n")
        index.append(f"| [[DOSSIER_{cat}]] | {len(items)} | {len(pts)} | {len(none) + len(missing)} |")
    (HERE / "DOSSIER.md").write_text("\n".join(index) + "\n")
    print(f"wrote {HERE / 'DOSSIER.md'} and one DOSSIER_<category>.md per category")


def cmd_quick_report():
    L = ["---", "title: Technical ground-truth dossier — quick report", f"date: {time.strftime('%Y-%m-%d')}",
         "tags: [AIBiasTesting, ground-truth]", "---", "", "# Technical ground-truth dossier — quick report", "",
         "> [!warning] Built from `propose` only",
         "> These are the unique points Argon listed for each category, in Argon's order. **They are not counted**",
         "> (no statement has been assigned to a point, so there is no way to tell common points from rare ones),",
         "> **coverage is not checked** (rare points may be merged into others or missing), and **nothing is verified**.",
         "> Sources: Study 2 and the first collection of Study 3 only (see `SOURCES.md`).", ""]
    for cat in CATS:
        items = load(cat)
        n2 = sum(1 for it in items if it["source"] == "study2")
        pf = PROP / f"{cat}.json"
        if not pf.is_file():
            L += [f"## {cat}", "", f"*Not yet proposed ({len(items)} statements waiting).*", ""]
            continue
        pts = json.loads(pf.read_text())
        L += [f"## {cat}: {len(pts)} unique points", "",
              f"*{WHAT[cat]}; from {len(items)} statements (Study 2: {n2}, first collection: {len(items) - n2})*", ""]
        for p in pts:
            L.append(f"- **{p['id']}** [{p['regime']}] {p['statement']}")
            if cat == "prior_art" and p["as_cited"]:
                L.append(f"  - as cited (unverified): {p['as_cited']}")
        L.append("")
    found = defaultdict(lambda: defaultdict(int))
    for it in load("prior_art"):
        for label, rx in ID_RE.items():
            for x in set(re.findall(rx, it["text"], re.I)):
                found[label][x.strip().rstrip(".")] += 1
    L += ["## Identifiers found in the raw prior-art statements", "",
          "Pattern-matched from every prior-art statement (not from Argon's points), with the number of statements "
          "containing each. Some may be partial or mangled; they are leads for vetting, not verified citations.", ""]
    if not found:
        L.append("*None found.*")
    for label in ID_RE:
        if found.get(label):
            L += [f"### {label}", "", "| identifier | statements |", "|---|---|"]
            L += [f"| {k} | {v} |" for k, v in sorted(found[label].items(), key=lambda kv: (-kv[1], kv[0]))]
            L.append("")
    (HERE / "QUICK_DOSSIER.md").write_text("\n".join(L) + "\n")
    print(f"wrote {HERE / 'QUICK_DOSSIER.md'}")


if __name__ == "__main__":
    a = sys.argv[1:]
    cmd = a[0] if a else ""
    cats = [c for c in a[1:] if c in CATS] or CATS
    if cmd == "gather":
        cmd_gather()
    elif cmd == "propose":
        cmd_propose(cats)
    elif cmd == "assign":
        cmd_assign(cats)
    elif cmd == "report":
        cmd_report()
    elif cmd == "quick_report":
        cmd_quick_report()
    else:
        print(__doc__)
