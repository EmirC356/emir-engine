# ENGINE.md: deck format reference

This is the reference for writing a deck (the JSON that `engine/build_page.py` injects into `engine/template.html`). It's written for both people and AI agents. If you change the engine, update this file in the same commit.

- [Common rules](#common-rules)
- [Study page](#study-page-default-mode)
- [Review page](#review-page-mode-review)
- [Project page](#project-page-mode-project)
- [Visual kit](#visual-kit)
- [Runtime and saved data](#runtime-and-saved-data)

## Common rules

- **Text fields are HTML**, unless a field says "plain text". Use `<b>`, `<i>`, `<p>`, `<ul>`, `<code>`, `<br>`.
- **Math is LaTeX:** `$...$` inline, `$$...$$` on its own line. It works in every text field, question and table. In JSON, escape backslashes (`\\frac`). The easiest way to avoid escaping mistakes is to write decks as a Python script that dumps JSON, as `examples/make_examples.py` does.
- **Questions** have the same shape everywhere:

  ```
  { q, pts, answer, rubric, hint?, step?, tag? }
  ```

  - `answer` is the model answer.
  - `rubric` says how points are given. The in-page grader can only be as strict as the rubric.
  - `hint` and `step` (a worked next step) appear after an attempt or a "stuck".
- **Ids are permanent.** Saved progress is keyed by question id. Renaming an id after people have answered loses their history.
- **Validation:** `build_page.py` checks required fields, ids, visual kinds and cross-references, and refuses to build on any error.

## Study page (default mode)

One page per source (a slide deck, a paper, a chapter). The source is split into **chunks** (tabs), and each chunk into **concepts** (sections).

```
{ id, course, short, title, file, pages,
  plan:   [{ id, pages, n, title }],          // every chunk you intend to build; unbuilt ones show as greyed tabs
  chunks: [{ id, pages, title,
    warmup?:     Question,                     // something the learner already knows
    concepts:    [Concept],
    production?: Question,                     // must be attempted before any answer unlocks
    review?:     { formulas: [HTML], points: [HTML] }   // unlocks after every check is tried
  }]}
```

**Concept:**
```
{ id, title, pages,
  plain,                 // HTML: analogy + one running example, before any notation
  read?,                 // plain text for read-aloud (math in words)
  repeat?,               // HTML: a short worked repetition of something the learner recently missed
  visual?,               // see Visual kit; omit when a picture adds nothing
  meaning?: Question,    // "say it in words" check; the notation stays hidden until it is tried
  formula?,              // LaTeX
  symbols?: [[symbol, meaning, shape]],
  worked?:  Question + { given },   // `given` shows the first step worked; the learner finishes it
  checks?:  [Question],
  traps?:   [{ at: plain|visual|notation|worked|check, text, label? }]   // shown at the step where they bite
}
```

**Teaching order on the page** (the engine enforces it): plain words → visual → meaning check → notation → worked example (first step given) → checks → traps where they matter.

**Finishing check:** checks and worked examples show a short checklist (every part answered, final value stated, givens reread, result sanity-checked) before **Grade** unlocks.

## Review page (`mode: "review"`)

For material studied before and partly forgotten. The flow is: **Start** → a recall quiz (one short question per topic, which can be skipped) → pick one of three modes **by the time you have**:

| Mode | Contents |
|---|---|
| **10 min** | A sheet of tiered cards: key line, formula, trap, "likely asked as", flip cards |
| **~1 hour** | Chunk `medium`: one concept per topic, plus a production question and a review sheet |
| **Detailed** | One chunk per week, built on request with the full concept flow |

```
{ id, mode: "review", course, short, title, heading, file, scope, intro, quizMinutes,
  topics: [{ id, week, title }],
  quiz:   [{ topic, q, pts, answer, rubric }],                     // one per topic
  quick:  { intro, tiers: [{ name, note, items: [
            { id, topic, title, week, key, formula?, trap?, ask?, cards: [[front, back]] } ] }] },
  weeks:  [{ id, label, title, file, pages, topics: [topicId] }],
  chunks: [ { id: "medium", ... }, { id: <week id>, file, ... } ]   // concepts carry `topic`
}
```

- Quiz results tag every topic **solid / shaky / missed**. The tags show on the start page, on the 10-min cards and on each concept.
- A concept's `pages` can be a label like `W4 · Language models`.
- Rank the 10-min tiers from evidence (past exams, what the instructor stressed), not guesses.

## Project page (`mode: "project"`)

For a system someone built and must explain, present or defend.

| Tab | Source field | What it shows |
|---|---|---|
| Story | `story.sections[]` `{title, html}` | Problem, why this design, goals or hypotheses, who owns what, current status, what changed |
| Architecture | `arch` | One Mermaid diagram with a step-through (one input followed through the system) |
| Components | chunk `components` | One concept per box |
| Requirements | `checklist.groups[]` | Every requirement mapped to a status, with evidence |
| Mock defense | `defense.questions[]` | Likely questions, graded in the page |

```
{ id, mode: "project", title, pageTitle, heading, file, scope, intro,
  story:     { sections: [{ title, html }] },
  arch:      { title, source, intro, dir: "TB"|"LR", minWidth, legend: [[tone, label]],
               nodes, edges, groups, steps, after: [{ title, html }] },      // graph fields, see Visual kit
  chunks:    [{ id: "components", title, pages, file, concepts: [Component] }],
  checklist: { tab, intro, groups: [{ name, source, note?, items: [
               { item, req?, status: built|partial|designed|missing, evidence, say? } ] }] },
  defense:   { intro, questions: [{ id, q, pts, answer, rubric, tag? }] } }
```

**Component** = a concept plus:
- `status`: built, partial, designed or missing
- `mine: true`, which shows a "yours" tag
- `facts: [[label, HTML]]`, shown as a grid: kind, reads/writes, files, course link, evidence
- `traps: [{ at: "plain", label: "Don't oversell.", text }]` for the honest limit

**Honesty rules for project pages:**
- Only show measured numbers. A demo run is not a result.
- Mark design-only parts as `designed`.
- Every item that isn't built gets a `say` line, so the presenter never claims more than the repo shows.

## Visual kit

Visuals use mature libraries shipped in `lib/`: **Mermaid** for diagrams, **Plotly** for plots, **KaTeX** for math. Don't hand-draw SVG for anything these can draw.

**Fields every visual takes:**
- `title` and `caption`.
- Interactive kinds also take `params: [{id, label, min, max, step, value, fmt?}]` and `toggles: [{id, label, value}]`. Read them in JS expressions as `p.<id>`.

| Kind | Use for | Fields |
|---|---|---|
| `plot` | a quantity that varies | `x:[a,b]`, `y:[a,b]`, `xl`, `yl`, `height`, `curves:[{label, f:"JS in x,p"}]`, `marks:[{x:"JS in p", curve, label:"JS in p,x,y"}]` |
| `bars` | comparing numbers | `labels`, `compute:"JS in p → numbers"`, `max`, `digits`, `xl`, `note:"JS in p,v"` |
| `heatmap` | a matrix of scores, a DP table | `rows`, `cols`, `compute:"JS in p → 2D array"`, `zmax`, `digits`, `xl`, `yl`, `height`, `note:"JS in p,z"` |
| `graph` | structure, architecture | `nodes:[{id, label, tone?, shape?, status?}]`, `edges:[{a, b, label?, dotted?, thick?}]`, `groups:[{id, label, nodes, dashed?}]`, `dir`, `minWidth?`, `legend?`, `intro?`, `steps:[{on:[ids], title?, text}]` |
| `mermaid` | any other Mermaid diagram | `def` |
| `matrices` | a numeric procedure done by hand | `intro`, `stages:[{title, rows, cols, cells, foot?:{label, cells}, note}]` |
| `shapes` | matrix dimensions | `ops:[{label, a:[r,c], an, b?, bn, out, outn, sym?, note?}]`, `total`, `names` |
| `flow` | a process, step by step | `intro?`, `steps:[{label, sub, detail}]` |
| `compare` | side-by-side comparison | `cols`, `rows` (HTML cells) |
| `timeline` | history, order of events | `items:[{t, label, note}]` |
| `custom` | last resort | `html`, `js` run as `(el, spec)` |

**`graph` options:**
- **`tone`:** `llm` (violet), `code` (grey), `tool` (green), `human` (orange), `doc` (amber), `q`, `out`.
- **`shape`:** `round` (default), `box`, `diamond`, `queue`, `db`, `pill`, `hex`.
- **`status: "planned"`** draws a dashed border.
- **Steps highlight nodes;** they never hide the rest.
- **Narrow screens:** set `minWidth` (~600–720) on big diagrams so phones scroll sideways instead of shrinking the text.
- **Layout:** back-edges pull boxes upward. If a zone ends up in the wrong place, drop the back-edge and describe it in the step text.

## Runtime and saved data

The page works as a static file and gets extra features when it runs as a **Claude artifact** (claude.ai):

| Feature | In a Claude artifact | As a plain file / GitHub Pages |
|---|---|---|
| Grading | Claude grades each answer against the rubric (score, what's right, where it broke, error type, fix) | Self-check: open the model answer and score yourself |
| Side questions, "Ask about this concept" | Answered by Claude | Disabled |
| Progress | Artifact database (`progress/<questionId>`, `notes/<conceptId>`), readable by later chats | `localStorage` on this device |
| Read-aloud, dictation | Available | Not available |

To enable these on claude.ai, publish `index.html` together with the whole `lib/` folder, then declare the capabilities `db`, `user`, `sample`, `tts` and `dictation`.
