"""Build a study page: template.html + deck JSON -> one HTML page (plus the shared lib/ folder next to it).

Usage: python3 engine/build_page.py examples/<deck>.json docs/<page>.html
The page loads Mermaid, Plotly and KaTeX from ./lib, so lib/ is copied next to the output if it isn't there.
Works for deck pages (plan + chunks), review pages (mode "review": topics, quiz, weeks, chunks)
and project pages (mode "project": story, arch, chunks[components], checklist, defense).
The deck JSON is validated (ids, required fields, visual kinds) before writing.
"""
import json, sys, pathlib, shutil

KINDS = {"plot", "bars", "heatmap", "shapes", "graph", "mermaid", "matrices", "flow", "compare", "timeline", "custom"}

def check(deck):
    errs = []
    review = deck.get("mode") == "review"
    project = deck.get("mode") == "project"
    need = ("id", "course", "title", "file", "topics", "quiz", "chunks") if review else ("id", "title", "file", "story", "arch", "chunks", "checklist", "defense") if project else ("id", "course", "title", "file", "plan", "chunks")
    for k in need:
        if k not in deck: errs.append(f"deck missing '{k}'")
    plan_ids = {p["id"] for p in deck.get("plan", [])}
    if project:  # one chunk 'components'; architecture nodes/edges/steps must reference real ids
        plan_ids = {"components"}
        a = deck.get("arch", {}); nids = {n["id"] for n in a.get("nodes", [])}
        for e in a.get("edges", []):
            for end in (e["a"], e["b"]):
                if end not in nids: errs.append(f"arch edge to unknown node {end}")
        for g in a.get("groups", []):
            for n in g["nodes"]:
                if n not in nids: errs.append(f"arch group {g['id']} unknown node {n}")
        for i, s in enumerate(a.get("steps", [])):
            for n in s.get("on", []):
                if n not in nids: errs.append(f"arch step {i} unknown node {n}")
        for g in deck.get("checklist", {}).get("groups", []):
            for it in g["items"]:
                if it.get("status") not in ("built", "partial", "designed", "missing"): errs.append(f"checklist item {it.get('item','?')[:30]} bad status")
        ids = set()
        for q in deck.get("defense", {}).get("questions", []):
            if q.get("id") in ids: errs.append(f"duplicate defense id {q.get('id')}")
            ids.add(q.get("id"))
            for f in ("id", "q", "answer", "rubric"):
                if f not in q: errs.append(f"defense {q.get('id')} missing {f}")
    if review:  # review pages: chunk ids are 'medium' or a week id; topics must exist
        plan_ids = {"medium"} | {w["id"] for w in deck.get("weeks", [])}
        tids = {t["id"] for t in deck.get("topics", [])}
        for q in deck.get("quiz", []):
            if q.get("topic") not in tids: errs.append(f"quiz topic {q.get('topic')} not in topics")
            for f in ("q", "answer", "rubric"):
                if f not in q: errs.append(f"quiz {q.get('topic')} missing {f}")
        for ch in deck.get("chunks", []):
            for k in ch.get("concepts", []):
                if k.get("topic") and k["topic"] not in tids: errs.append(f"{k['id']} topic {k['topic']} not in topics")
    seen = set()
    for ch in deck.get("chunks", []):
        if ch["id"] not in plan_ids: errs.append(f"chunk {ch['id']} not in plan")
        for k in ch.get("concepts", []):
            if k["id"] in seen: errs.append(f"duplicate concept id {k['id']}")
            seen.add(k["id"])
            for f in ("title", "pages", "plain"):
                if f not in k: errs.append(f"{k['id']} missing {f}")
            v = k.get("visual")
            if v and v.get("kind") not in KINDS: errs.append(f"{k['id']} bad visual kind {v.get('kind')}")
            qs = [k.get("meaning"), k.get("worked"), *k.get("checks", [])]
            for q in filter(None, qs):
                for f in ("q", "answer", "rubric"):
                    if f not in q: errs.append(f"{k['id']} question missing {f}")
    return errs

def main(src, out):
    here = pathlib.Path(__file__).parent
    deck = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
    errs = check(deck)
    if errs:
        print("\n".join(errs)); sys.exit(1)
    blob = json.dumps(deck, ensure_ascii=False).replace("<", "\\u003c")
    html = (here / "template.html").read_text(encoding="utf-8")
    title = deck.get("pageTitle") or f"{deck.get('course', '')} {deck.get('short', deck.get('title', ''))} study".replace("  ", " ").strip()
    html = html.replace("__TITLE__", title).replace("__DECK_JSON__", blob)
    out = pathlib.Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    lib_src, lib_dst = here.parent / "lib", out.parent / "lib"
    if lib_src.is_dir() and not lib_dst.exists():
        shutil.copytree(lib_src, lib_dst)
    print(f"wrote {out} ({len(html)//1024} KB, {len(deck['chunks'])} chunk(s))")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
