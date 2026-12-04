# Instructions for AI assistants working on this repo

These rules apply to every assistant and every model (Claude, GPT, Gemini, free or local
models, any tool). `AGENTS.md` and `CLAUDE.md` hold the same text; change both together.

1. Read `docs/project/README.md` first, then 01 to 05 and 07 in that folder. They hold the
   goal, the rules, every phase, the commands, what is left and how to write code.
2. Work in Lue's local repo and commit there; Lue pushes. Work on the newest version
   branch (`v0.N`, the development branch; see `docs/project/03-phases.md`). Do not touch
   `main` or the released version branch unless Lue asks for a release.
3. Never tune code to hit a golden value; flag pending inputs, never back-solve. Ask
   before adding a dependency. Never handle secrets.
4. After every piece of work, update `docs/project/` (at least `06-worklog.md`, plus 03 and
   05 when they change), run `uv run pytest -q` and `uv run ruff check .`, then commit.
5. Code must follow `docs/project/07-code-guidelines.md`. It is the bar the existing code
   meets; match it, not a lower one. Before you commit code, go through its review
   checklist and paste the ticked checklist into your final message. A box you cannot tick
   is reported as such, never ticked anyway.
