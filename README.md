# EMIR engine

**Explain · Model · Interrogate · Reinforce.** EMIR turns slides, old course material and your own projects into interactive study pages that make you **try before they explain**. It's built to be driven by Claude: Claude writes a small JSON deck, the engine turns it into a page, and inside claude.ai Claude also grades your answers in the page.

```mermaid
flowchart LR
  E["Explain<br/>plain words, analogy,<br/>a visual"] --> M["Model<br/>a worked example,<br/>first step given"]
  M --> I["Interrogate<br/>you answer, graded<br/>against a rubric"]
  I --> R["Reinforce<br/>misses come back as<br/>worked repetitions"]
  R -.-> E
```

**Live demos** (invented content; grading falls back to self-check outside claude.ai):
[Study page](https://emirc356.github.io/emir-engine/study.html) · [Review page](https://emirc356.github.io/emir-engine/review.html) · [Project page](https://emirc356.github.io/emir-engine/project.html)

![Project page: architecture walk-through](docs/img/project-arch.png)

## Three page types

| Page | For | What you do in it |
|---|---|---|
| **Study** | A slide deck, paper or chapter you're learning now | Chunks of 5–10 slides. Each concept goes plain words → visual → "say it in words" check → notation → worked example → graded checks, with traps flagged at the step where they bite |
| **Review** | Material you studied weeks ago and forgot | A recall quiz shows what's gone. Then pick by the time you have: a **10-minute** sheet, a **~1 hour** pass over everything, or **detailed** week by week |
| **Project** | A system you built and must present or defend | Story, an architecture diagram you step through, every component (LLM or code, status, honest limits), the requirements checklist, a graded **mock defense** |

## What makes it different

- **Attempt first.** Answers, notation and review sheets stay locked until you've tried. A finishing checklist (every part answered, final value stated, givens reread) runs before grading, because most lost points are lost at the end of an answer.
- **Specific feedback.** In claude.ai each answer is graded against the deck's rubric. You get what's right (quoting you), the first step where it broke, the error type (concept gap, mechanics, slip, missing part, illusion of knowing) and the fix.
- **Real visuals.** Mermaid, Plotly and KaTeX are bundled, so there are no hand-drawn diagrams and no CDN at runtime. There are sliders for quantities that vary and step-throughs for procedures and architectures.
- **Honest project pages.** Every component is marked *built, partly built, designed* or *missing*, and every gap has a "say" line, so you never claim more than the repo shows.

## Quick start

```bash
git clone https://github.com/EmirC356/emir-engine && cd emir-engine
python3 examples/make_examples.py                                   # writes the demo decks
python3 engine/build_page.py examples/demo-study.json out/study.html   # validates + builds (copies lib/ next to it)
open out/study.html                                                 # or serve the folder
```

Optional check (renders every view at desktop and phone width, fails on errors or sideways overflow):
```bash
pip install playwright && playwright install chromium
python3 engine/check_page.py out/study.html --shots out/shots
```

## Using it with Claude

The `skills/` folder has two Claude skills:
- **`study-pages`:** how to plan chunks, write decks, verify numbers, build, check and publish. Commands like `build <course> deck 6`, `next 3`, `review <course>`, `project <name>`, `update project <name>`.
- **`learning-coach`:** the teaching rules the decks follow: intuition before notation, attempt-first, error types, the finishing check.

To set them up:
1. Add both skills to Claude (claude.ai → Settings → Skills, or your Claude Code skills folder).
2. Fill in the **Setup** block at the top of `study-pages/SKILL.md`: where this repo lives, where your slides are, and an optional learner profile.
3. In a chat, say `build <course> deck <n>` and attach or point to the slides.

Inside claude.ai the page is published as an artifact with `index.html` plus `lib/`. That turns on in-page grading, side questions, read-aloud and progress stored where later chats can read it (see [ENGINE.md → Runtime](ENGINE.md#runtime-and-saved-data)).

## Repo layout

```
engine/     template.html (the whole page engine), build_page.py, check_page.py
lib/        Mermaid, Plotly, KaTeX (+ fonts), loaded by the page at runtime
examples/   make_examples.py and the three demo decks (invented content)
docs/       built demos for GitHub Pages
skills/     study-pages and learning-coach Claude skills
ENGINE.md   the deck format for all three page types and the visual kit
```

## Notes

- **Your decks stay yours.** Decks built from course slides usually contain copyrighted material and sometimes graded work. Keep them out of public repos (`decks-private/` is git-ignored).
- **Fonts:** the page loads Fraunces and IBM Plex from Google Fonts. Offline, it falls back to system fonts.
- **Licence:** MIT for this repo. Bundled libraries keep their own licences (see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
