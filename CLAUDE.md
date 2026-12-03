# Working on the EMIR engine

- `ENGINE.md` is the single source of truth for the deck format, the three page modes and the visual kit. Any change to `engine/template.html` or `engine/build_page.py` updates ENGINE.md in the same commit.
- After an engine change, rebuild the demos and run the checker:
  ```
  python3 examples/make_examples.py
  for m in study review project; do python3 engine/build_page.py examples/demo-$m.json docs/$m.html; done
  for m in study review project; do python3 engine/check_page.py docs/$m.html; done
  ```
  If `lib/` changed, refresh `docs/lib/`.
- Public repo: only invented demo content. Real decks (course slides, graded work, teammates' projects) go in `decks-private/` or outside the repo, never in a commit.
- The skills in `skills/` are the public, generic versions. Keep personal paths and profiles out of them.
- Commit messages: imperative, one line, then details if needed.
