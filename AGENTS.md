# Instructions for AI assistants working on this repo

1. Read `docs/project/README.md` first, then 01 to 05 in that folder. They hold the goal,
   the rules, every phase, the commands and what is left.
2. Work in Lue's local repo and commit there; Lue pushes. Work on the newest version
   branch (`v0.N`, the development branch; see `docs/project/03-phases.md`). Do not touch
   `main` or the released version branch unless Lue asks for a release.
3. Never tune code to hit a golden value; flag pending inputs, never back-solve. Ask
   before adding a dependency. Never handle secrets.
4. After every piece of work, update `docs/project/` (at least `06-worklog.md`, plus 03 and
   05 when they change), run `uv run pytest -q` and `uv run ruff check .`, then commit.
5. Before writing code, read `docs/project/07-code-guidelines.md` and end your work with
   its review checklist.
