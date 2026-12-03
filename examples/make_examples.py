"""Writes the three demo decks (all content invented for the demo): study, review and project.

    python3 examples/make_examples.py
    python3 engine/build_page.py examples/demo-study.json   docs/study.html
    python3 engine/build_page.py examples/demo-review.json  docs/review.html
    python3 engine/build_page.py examples/demo-project.json docs/project.html
"""
import json, pathlib

HERE = pathlib.Path(__file__).parent
def save(name, deck):
    (HERE / name).write_text(json.dumps(deck, ensure_ascii=False, indent=1), encoding="utf-8"); print("wrote", name)

# ---------------------------------------------------------------- study page
DIJ_NODES = [dict(id=n, label=n) for n in "ABCDE"]
DIJ_EDGES = [dict(a="A", b="B", label="4"), dict(a="A", b="C", label="1"), dict(a="C", b="B", label="2"),
             dict(a="B", b="D", label="1"), dict(a="C", b="D", label="5"), dict(a="D", b="E", label="3")]

study = dict(
    id="demo-gs101-w3", course="GS 101", short="W3", title="Week 3: Shortest paths", file="GS101-week3.pdf (fictional)", pages=24,
    plan=[dict(id="c1", pages="4–12", n=9, title="BFS and Dijkstra"), dict(id="c2", pages="13–22", n=10, title="Negative edges, Bellman-Ford")],
    chunks=[dict(id="c1", pages="4–12", title="BFS and Dijkstra",
        warmup=dict(q="What does a queue return first: the item added first or last?", pts=1,
                    answer="The item added first (first in, first out).", rubric="1 pt: first in, first out."),
        concepts=[
            dict(id="c1k1", title="BFS finds fewest-edge paths", pages="4–7",
                 plain="<p>Breadth-first search explores a graph in <b>rings</b>: first every node one edge away, then every node two edges away, and so on. A queue keeps that order: nodes found earlier are expanded earlier.</p><p>Analogy: news spreading through friends. Day 1 your friends hear it, day 2 their friends, day 3 theirs. The day someone hears it is their distance from you.</p>",
                 read="Breadth first search explores in rings: first everything one edge away, then two edges away. A queue keeps the order. The ring a node is found in is its distance in edges.",
                 visual=dict(kind="graph", title="BFS from A: rings by number of edges", nodes=DIJ_NODES, edges=[dict(a=e["a"], b=e["b"]) for e in DIJ_EDGES],
                             steps=[dict(on=["A"], text="Distance 0: start at A."), dict(on=["B", "C"], text="Distance 1: A's neighbours B and C join the queue."),
                                    dict(on=["D"], text="Distance 2: D is reached from B (or C)."), dict(on=["E"], text="Distance 3: E is reached from D.")]),
                 meaning=dict(q="Why must BFS use a queue rather than a stack?", pts=1, answer="A queue expands nodes in the order they were found, so all distance-1 nodes are expanded before any distance-2 node. A stack would dive deep first (that's DFS).",
                              rubric="1 pt: order found = order expanded / rings kept intact.", hint="Think about which node gets expanded next."),
                 formula="$$d(v) = d(u) + 1 \\quad \\text{when } v \\text{ is first discovered from } u$$",
                 symbols=[["$d(v)$", "number of edges on the shortest path from the start to $v$", "integer"], ["$u$", "the node being expanded", ""]],
                 worked=dict(given="Graph: A–B, A–C, B–D, C–D, D–E. Start at A.<br>Step 1: expand A → B and C get $d=1$; queue = [B, C].",
                             q="Continue BFS. Give $d$ for D and E and the final order nodes leave the queue.", pts=2,
                             answer="Expand B → D gets d = 2; queue [C, D]. Expand C → D already seen. Expand D → E gets d = 3. Order: A, B, C, D, E. d(D) = 2, d(E) = 3.",
                             rubric="1 pt d(D) = 2 and d(E) = 3. 1 pt order A, B, C, D, E.", hint="A node gets its distance the first time it is seen, never later.", step="Expand B next: which unseen neighbour does it add?"),
                 checks=[dict(q="BFS on a weighted graph returns A→B (one edge, weight 4) as the path from A to B. Is that the cheapest path in the weighted graph above? Explain.", pts=2, tag="explain",
                              answer="No. BFS counts edges, not weights. A→C→B costs 1 + 2 = 3 < 4. For weights you need Dijkstra.", rubric="1 pt no, with the 3 < 4 path. 1 pt BFS counts edges not weights.")],
                 traps=[dict(at="check", text="BFS gives shortest paths only when every edge costs the same.")]),
            dict(id="c1k2", title="Dijkstra: always finalize the closest unfinished node", pages="8–12",
                 plain="<p>With weights, rings don't work. Dijkstra keeps a <b>tentative distance</b> for every node and repeatedly finalizes the unfinished node with the smallest one. Finalizing is safe because every other route would have to pass through a node that is already farther away.</p><p>When a node is finalized, it <b>relaxes</b> its edges: if going through it is cheaper, the neighbour's tentative distance drops.</p>",
                 read="Dijkstra keeps a tentative distance for every node, repeatedly finalizes the closest unfinished one, and relaxes its edges: if going through it is cheaper, the neighbour's distance drops.",
                 visual=dict(kind="matrices", title="Dijkstra from A on the weighted graph", intro="Edges: A–B 4, A–C 1, C–B 2, B–D 1, C–D 5, D–E 3. Press <b>Next step</b>.",
                             stages=[dict(title="finalize A (0)", rows=list("ABCDE"), cols=["dist", "via"], cells=[["0", "–"], ["4", "A"], ["1", "A"], ["∞", ""], ["∞", ""]], note="A's edges give B = 4 and C = 1."),
                                     dict(title="finalize C (1)", rows=list("ABCDE"), cols=["dist", "via"], cells=[["0", "–"], ["3", "C"], ["1", "A"], ["6", "C"], ["∞", ""]], note="Through C: B drops 4 → 3, D becomes 6."),
                                     dict(title="finalize B (3)", rows=list("ABCDE"), cols=["dist", "via"], cells=[["0", "–"], ["3", "C"], ["1", "A"], ["4", "B"], ["∞", ""]], note="Through B: D drops 6 → 4."),
                                     dict(title="finalize D (4), then E (7)", rows=list("ABCDE"), cols=["dist", "via"], cells=[["0", "–"], ["3", "C"], ["1", "A"], ["4", "B"], ["7", "D"]], note="Final: A 0, C 1, B 3, D 4, E 7. Path to E: A → C → B → D → E.")]),
                 meaning=dict(q="In one sentence: what does 'relax an edge u→v' do?", pts=1, answer="If d(u) + w(u,v) is smaller than v's current tentative distance, lower v's distance to that and record u as its predecessor.", rubric="1 pt compare-and-lower with the edge weight.", hint="Is going through u cheaper?"),
                 formula="$$d(v) \\leftarrow \\min\\big(d(v),\\ d(u) + w(u,v)\\big)$$",
                 symbols=[["$w(u,v)$", "weight of the edge from $u$ to $v$", "≥ 0"], ["$d(v)$", "tentative distance from the start to $v$", ""]],
                 worked=dict(given="Same graph, but start at C.<br>Step 1: finalize C (0): A = 1, B = 2, D = 5.", q="Finish Dijkstra from C. Final distances?", pts=2,
                             answer="Finalize A (1): B stays 2 (1 + 4 = 5 > 2). Finalize B (2): D = min(5, 3) = 3. Finalize D (3): E = 6. Final: C 0, A 1, B 2, D 3, E 6.",
                             rubric="1 pt D = 3 via B. 1 pt all final distances.", hint="Next, finalize the smallest unfinished distance.", step="Finalize A (1): does going through A improve B?"),
                 checks=[dict(q="Why does Dijkstra fail if an edge can be negative? Give a 3-node example.", pts=2, tag="explain",
                              answer="A finalized node could later get cheaper through a negative edge. Example: A→B 2, A→C 3, C→B −2. Dijkstra finalizes B at 2, but A→C→B costs 1.",
                              rubric="1 pt reason (finalized too early). 1 pt valid example.")],
                 traps=[dict(at="notation", text="Finalize by smallest <b>tentative distance</b>, not by smallest edge weight from the last node.")])],
        production=dict(q="Graph: S–X 2, S–Y 6, X–Y 3, X–Z 7, Y–Z 1. (a) Run Dijkstra from S and give every distance. (b) Would BFS give the same path to Z? Why?", pts=4,
                        answer="(a) S 0, X 2, Y 5 (via X), Z 6 (via Y). (b) No: BFS picks fewest edges, e.g. S→X→Z or S→Y→Z (2 edges), costing 9 or 7, not the cheapest 6 (S→X→Y→Z, 3 edges).",
                        rubric="2 pts all distances. 1 pt BFS path differs. 1 pt reason (edges vs weights).", hint="Keep a table of tentative distances."),
        review=dict(formulas=["BFS: $d(v) = d(u) + 1$ on first discovery", "Relax: $d(v) \\leftarrow \\min(d(v),\\ d(u) + w(u,v))$"],
                    points=["BFS = fewest edges; Dijkstra = least total weight, with non-negative weights.", "Finalize the smallest tentative distance, then relax its edges."]))])
save("demo-study.json", study)

# ---------------------------------------------------------------- review page
topics = [("rep", "W1", "Graph representations"), ("bfs", "W2", "BFS"), ("dfs", "W2", "DFS"), ("dij", "W3", "Dijkstra")]
review = dict(
    id="demo-gs101-review", mode="review", course="GS 101", short="review", title="Review: Weeks 1–3", heading="Weeks 1–3, before the final",
    file="GS101 weeks 1–3 (fictional)", scope="W1–W3", quizMinutes=5,
    intro="<p>A fictional course to show the review mode. Take the recall quiz (or skip it), then pick a mode by the time you have.</p>",
    topics=[dict(id=i, week=w, title=t) for i, w, t in topics],
    quiz=[dict(topic="rep", pts=2, q="Adjacency matrix vs adjacency list: memory for a graph with $n$ nodes and $m$ edges?", answer="Matrix: $O(n^2)$. List: $O(n + m)$.", rubric="1 pt each."),
          dict(topic="bfs", pts=2, q="Which data structure does BFS use, and what does it compute on an unweighted graph?", answer="A queue; the fewest-edge distance from the start to every reachable node.", rubric="1 pt queue. 1 pt fewest-edge distances."),
          dict(topic="dfs", pts=2, q="Name one problem DFS solves naturally.", answer="Cycle detection, topological sort, connected components, reachability (any one).", rubric="2 pts any valid problem with a one-line reason; 1 pt name only."),
          dict(topic="dij", pts=2, q="Write the relaxation step of Dijkstra.", answer="$d(v) \\leftarrow \\min(d(v),\\ d(u) + w(u,v))$", rubric="2 pts correct min; 1 pt idea without the formula.")],
    quick=dict(intro="<p>Tiers are invented for the demo. In real use they come from the course's past exams.</p>", tiers=[
        dict(name="Almost certain", note="every past exam", items=[
            dict(id="q-dij", topic="dij", title="Dijkstra by hand", week="W3", key="Finalize the smallest tentative distance, relax its edges, repeat.", formula="$$d(v) \\leftarrow \\min(d(v),\\ d(u)+w(u,v))$$",
                 trap="Fails with negative edges.", ask="Fill a distance table step by step.", cards=[["Order nodes are finalized?", "By increasing final distance."], ["Why no negative edges?", "A finalized node could get cheaper later."]])]),
        dict(name="Likely", note="", items=[
            dict(id="q-bfs", topic="bfs", title="BFS layers", week="W2", key="Queue; nodes expanded in order found; distance = ring number.", cards=[["BFS on weighted graphs?", "Counts edges, ignores weights."], ["Running time?", "$O(n + m)$"]]),
            dict(id="q-rep", topic="rep", title="Representations", week="W1", key="Matrix $O(n^2)$, list $O(n+m)$; list for sparse graphs.", cards=[["Edge lookup in a matrix?", "$O(1)$"], ["Sparse graph: which one?", "Adjacency list."]])])]),
    weeks=[dict(id="w1", label="W1", title="Graphs", file="GS101-week1.pdf", pages=20, topics=["rep"]),
           dict(id="w2", label="W2", title="BFS and DFS", file="GS101-week2.pdf", pages=22, topics=["bfs", "dfs"]),
           dict(id="w3", label="W3", title="Shortest paths", file="GS101-week3.pdf", pages=24, topics=["dij"])],
    chunks=[dict(id="medium", title="Weeks 1–3 in one chunk", pages="W1–W3", file="GS101 weeks 1–3", concepts=[
        dict(id="m1", topic="rep", title="Adjacency matrix vs list", pages="W1",
             plain="<p>A matrix stores a cell for every pair of nodes; a list stores only the edges that exist. Real graphs are usually sparse, so lists win on memory.</p>",
             visual=dict(kind="bars", title="Cells stored", labels=["matrix  n²", "list  n + m"], compute="[p.n*p.n, p.n + p.m]", digits=0, xl="entries",
                         params=[dict(id="n", label="nodes n", min=10, max=1000, step=10, value=100), dict(id="m", label="edges m", min=10, max=5000, step=10, value=300)],
                         note="'Matrix uses ' + (v[0]/v[1]).toFixed(1) + '× the memory of the list.'"),
             checks=[dict(q="A graph has 1,000 nodes and 2,000 edges. Which representation, and why?", pts=2, answer="Adjacency list: n + m = 3,000 entries vs n² = 1,000,000.", rubric="1 pt list. 1 pt the numbers or sparse argument.")]),
        dict(id="m2", topic="bfs", title="BFS", pages="W2", plain="<p>Queue-based ring-by-ring search; gives fewest-edge distances in $O(n+m)$.</p>",
             checks=[dict(q="Why is BFS $O(n + m)$?", pts=2, answer="Each node is enqueued once and each edge is looked at once (twice if undirected).", rubric="1 pt nodes once. 1 pt edges once.")]),
        dict(id="m3", topic="dfs", title="DFS", pages="W2", plain="<p>Stack (or recursion) search that goes as deep as it can before backtracking. Finish order gives a topological sort of a DAG.</p>",
             checks=[dict(q="How does DFS detect a cycle in a directed graph?", pts=2, answer="It finds an edge to a node that is still on the current recursion stack (a back edge).", rubric="2 pts back edge to a node on the stack.")]),
        dict(id="m4", topic="dij", title="Dijkstra", pages="W3", plain="<p>Finalize the closest unfinished node, relax its edges, repeat. Needs non-negative weights.</p>", formula="$$d(v) \\leftarrow \\min(d(v),\\ d(u)+w(u,v))$$",
             checks=[dict(q="Edges A–B 4, A–C 1, C–B 2. Distance A→B?", pts=2, answer="3, via C (1 + 2).", rubric="1 pt 3. 1 pt via C.")])],
        production=dict(q="Directed graph: A→B, B→C, C→A, C→D. (a) Does it have a cycle? Show how DFS finds it. (b) Can it be topologically sorted?", pts=3,
                        answer="(a) Yes: DFS from A goes A→B→C, then C→A points to A, which is still on the stack: back edge, cycle A→B→C→A. (b) No: only DAGs have a topological order.",
                        rubric="2 pts back edge to a node on the stack. 1 pt no topological sort."),
        review=dict(formulas=["Matrix $O(n^2)$ · list $O(n+m)$", "BFS, DFS: $O(n+m)$", "Relax: $d(v) \\leftarrow \\min(d(v), d(u)+w(u,v))$"], points=["BFS = fewest edges · Dijkstra = least weight (w ≥ 0) · DFS = structure (cycles, order)"]))])
save("demo-review.json", review)

# ---------------------------------------------------------------- project page
def comp(id, title, label, status, facts, plain, limit=None, check=None, mine=False):
    k = dict(id=id, title=title, pages=label, status=status, facts=[list(f) for f in facts], plain=plain, mine=mine)
    if limit: k["traps"] = [dict(at="plain", label="Don't oversell.", text=limit)]
    if check: k["checks"] = [check]
    return k

project = dict(
    id="demo-inbox-bot", mode="project", title="Inbox Triage Bot (demo)", pageTitle="Demo project: Inbox Triage Bot",
    heading="Inbox Triage Bot", file="fictional repo docs", scope="demo snapshot",
    intro="<p>A fictional support-inbox assistant, used to show the project mode. It classifies incoming emails, drafts replies from a knowledge base, checks drafts in code, and sends anything risky to a human.</p>",
    story=dict(sections=[
        dict(title="The problem", html="<p>A small team answers 300 support emails a day; half are the same ten questions.</p>"),
        dict(title="Why an LLM, and why code around it", html="<p>Reading free text and writing replies needs an LLM. Deciding what may be sent without a human is a policy, so it's code.</p>"),
        dict(title="Where it stands", html="<ul><li><b>Built:</b> classifier, policy gate, draft writer, checker, review queue.</li><li><b>Designed:</b> learning from human edits.</li></ul>")]),
    arch=dict(title="Architecture: follow one email through", source="docs/architecture.md (fictional)", dir="TB", minWidth=600,
              intro="<p>Purple = LLM, grey = code, green = tool, orange = human, amber = document. Dashed = designed, not built.</p>",
              legend=[["llm", "LLM"], ["code", "code"], ["tool", "tool"], ["human", "human"], ["doc", "document"], ["planned", "designed, not built"]],
              nodes=[dict(id="IN", label="Incoming email", shape="pill", tone="human"), dict(id="CL", label="Classifier", tone="llm"), dict(id="PG", label="Policy gate", tone="code", shape="diamond"),
                     dict(id="KB", label="Knowledge base", tone="doc", shape="db"), dict(id="DW", label="Draft writer", tone="llm"), dict(id="CK", label="Checker", tone="code", shape="diamond"),
                     dict(id="HQ", label="Human review queue", tone="human", shape="queue"), dict(id="SD", label="Send", tone="tool"), dict(id="FL", label="Learn from edits", tone="llm", status="planned")],
              edges=[dict(a="IN", b="CL"), dict(a="CL", b="PG"), dict(a="PG", b="HQ", label="refund / legal / angry"), dict(a="PG", b="DW", label="routine"), dict(a="KB", b="DW", dotted=True),
                     dict(a="DW", b="CK"), dict(a="CK", b="DW", label="fail ≤ 2"), dict(a="CK", b="SD", label="pass"), dict(a="CK", b="HQ", label="2 fails"), dict(a="HQ", b="FL", dotted=True)],
              steps=[dict(on=["IN", "CL"], title="1 · Classify", text="An LLM labels the email (topic, sentiment) as JSON checked against a schema."),
                     dict(on=["PG"], title="2 · Gate", text="Code decides: refunds, legal words or angry sentiment go straight to a human."),
                     dict(on=["DW", "KB"], title="3 · Draft", text="An LLM drafts a reply using only knowledge-base articles, each cited."),
                     dict(on=["CK"], title="4 · Check", text="Code checks every cited article exists and no price or date is invented. Fail → redraft, at most 2 times."),
                     dict(on=["SD", "HQ"], title="5 · Send or escalate", text="Pass → send. Otherwise a human decides."),
                     dict(on=["FL"], title="6 · Learn (design)", text="Human edits would become examples for the drafter. Not built.")]),
    checklist=dict(tab="Requirements", intro="<p>The client's requirements and where the project stands.</p>", groups=[dict(name="Client requirements", source="brief (fictional)", items=[
        dict(item="Never send a refund promise without a human", status="built", evidence="Policy gate routes refund topics to the queue; tested.", req="hard rule"),
        dict(item="Every factual claim cites an article", status="built", evidence="Checker rejects drafts with uncited claims."),
        dict(item="Answer 50% of routine emails automatically", status="partial", evidence="Pipeline works; rate not measured yet.", say="Not measured yet; the pilot week will tell."),
        dict(item="Improve from human edits", status="designed", evidence="Design only.", say="Planned after the pilot.")])]),
    defense=dict(questions=[
        dict(id="gate", q="Why is the policy gate code and not part of the LLM prompt?", answer="It's a hard rule with legal risk. Code is predictable and testable; a prompt instruction can be ignored.", rubric="1 pt predictability/testing. 1 pt risk of prompt being ignored.", pts=2),
        dict(id="check", q="How do you stop the drafter from inventing a price?", answer="The checker compares every number and date in the draft with the cited article in code; mismatches fail the draft.", rubric="2 pts check against the source in code.", pts=2),
        dict(id="rate", q="What's your automation rate?", answer="Not measured yet. The pipeline runs end to end; the pilot week will measure it.", rubric="2 pts honest: not measured, with plan.", pts=2)]),
    chunks=[dict(id="components", title="Components", pages="docs", file="fictional repo docs", concepts=[
        comp("cl", "Classifier", "classify.py", "built", [("Kind", "LLM + schema"), ("Output", "topic, sentiment")], "<p>Labels each email so the gate can route it.</p>",
             check=dict(q="What happens if the classifier returns invalid JSON?", answer="It retries once; if still invalid, the email goes to the human queue.", rubric="1 pt retry. 1 pt fallback to human.", pts=2), mine=True),
        comp("pg", "Policy gate", "gate.py", "built", [("Kind", "Code, 0 tokens"), ("Routes", "refund, legal, angry → human")], "<p>The one place that decides what may skip a human.</p>"),
        comp("dw", "Draft writer", "draft.py", "built", [("Kind", "LLM"), ("Reads", "email + knowledge-base articles")], "<p>Writes a reply citing articles.</p>", limit="Quality is only spot-checked so far.", mine=True),
        comp("ck", "Checker", "check.py", "built", [("Kind", "Code"), ("Checks", "citations exist; numbers match the source")], "<p>Grounded verification before sending.</p>"),
        comp("fl", "Learn from edits", "—", "designed", [("Kind", "LLM"), ("Status", "design only")], "<p>Human edits become examples for the drafter.</p>")])])
save("demo-project.json", project)
