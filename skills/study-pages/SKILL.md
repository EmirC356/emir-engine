---
name: study-pages
description: Build and extend interactive study pages with the EMIR engine. A study page per slide deck, review pages for old material, and project pages that explain a system you built. Use for build <course> deck <n>, build <course> week <x>-<y>, next 3, review <course>, project <name>, update project <name>, status, exam mode.
---

# Study pages (EMIR engine)

The engine turns a JSON **deck** into one interactive page. You (Claude) write the deck; the engine does the layout, visuals, grading and saving. Teaching rules come from the `learning-coach` skill: read it before writing content.

## Setup (the user fills this in once)

```
ENGINE_DIR   = <path to the emir-engine repo, e.g. ~/code/emir-engine>
SLIDES_DIR   = <where course slides live, e.g. ~/University/<term>/<COURSE>/Slides>
DECKS_DIR    = <where private decks are saved, e.g. ~/University/decks>   # never inside a public repo
PROFILE      = <optional: path to a learner profile (weak spots, exam dates, preferences)>
```

If a value is missing, ask once, then continue.

**Before building, read `ENGINE_DIR/ENGINE.md`.** It is the single source of truth for the deck format and the visual kit. If you change the engine, update ENGINE.md in the same step.

## Commands the user types

| They type | You do |
|---|---|
| `build <COURSE> deck <N>` / `build <COURSE> week <X>–<Y>` | Plan chunks for the whole source, build the first 3, publish after the first |
| `build <COURSE> deck <N> p<X>–<Y>` | Build exactly that range as one chunk |
| `next 3` / `next chunk` | Build the next planned chunks, adding repetitions of recent misses |
| `split at p18` / `make p20 its own concept` | Change the plan or chunk, rebuild, republish |
| `review <COURSE>` (+ scope) | Build a review page for older material: quiz, 10 min, ~1 hour, detailed |
| `review detailed <COURSE> <week>` | Add that week as a detailed chunk to the review page |
| `project <NAME>` | Build a project page: story, architecture, components, requirements, mock defense |
| `update project <NAME>` | Re-read the repo and docs, refresh every status and evidence line, republish |
| `status <COURSE>` | Coverage, scores, confident misses and error types from saved progress |
| `exam mode <COURSE>` | Add an `exam` chunk: a timed, mixed set across built chunks, weighted to misses |

## Workflow

1. **Read the source.**
   - Slides: `pdftotext` per page for titles, and render the pages you teach (`pdftoppm -r 80`). Text extraction drops equations and numbers.
   - Projects: read the newest approved design docs (check the branch and date), then the code for file names, tests and what is actually built, then the requirements (rubric, course instructions, client brief).
2. **Plan once.**
   - Cut chunks at concept boundaries, about 5–10 slides each.
   - Save the plan in the deck and show it in one line.
   - Go on unless the user objects.
3. **Read past results** when the page exists:
   - Misses are attempts with score < max, especially confident misses and "stuck".
   - Add a `repeat` (short worked repetition) for each due miss to the most related new concept.
4. **Write the deck as a Python script that dumps JSON.** This avoids LaTeX escaping bugs. Follow `learning-coach` for content and ENGINE.md for structure. One concept per idea.
5. **Verify every number.**
   - Recompute worked examples, answers and visual data in code.
   - Record source errors as `traps` at the step where they bite.
6. **Build and check.**
   - `python3 ENGINE_DIR/engine/build_page.py deck.json out/page.html` (it validates).
   - `python3 ENGINE_DIR/engine/check_page.py out/page.html --shots out/shots`.
   - Look at every new visual in the screenshots and fix overlaps.
7. **Publish.**
   - On claude.ai, publish `index.html` together with the whole `lib/` folder as one artifact, and declare `db`, `user`, `sample`, `tts` and `dictation`.
   - To update an existing page, republish into the same artifact (progress is keyed by question id). Send only `index.html` unless `lib/` changed.
8. **Save** the deck script and JSON to `DECKS_DIR`, never to the public engine repo.
9. **Report** in 1–3 lines: the link, what was added, what to do next.

## Writing rules that matter most

- Every question has a model `answer` and a points `rubric`. The grader is only as strict as the rubric.
- Toy examples have the same structure as the source's example, with smaller numbers.
- Visual first when it helps (see ENGINE.md for which kind fits what). A text-only concept is fine when a picture adds nothing.
- **Review pages:**
  - Rank the 10-minute tiers from evidence: past exams, an exam analysis, what the instructor stressed.
  - Modes are chosen by the time available, not by level.
- **Project pages:**
  - Only show measured numbers; a demo run is not a result.
  - Mark design-only parts `designed`.
  - Give every gap a `say` line.
  - Go deeper on the components the user owns (`mine: true`).

## If the engine folder is unreachable

Every built page contains the whole engine. Read an existing page and split it:
- The deck is the JSON inside `<script type="application/json" id="deck-data">` (with `<` written as `<`).
- The rest is the template. Put back `__DECK_JSON__` and `__TITLE__` to rebuild it.
