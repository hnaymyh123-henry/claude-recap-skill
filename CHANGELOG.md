# Changelog

## 1.0.0 — 2026-11-29

First public release.

- Five-part brief: what the project is → philosophy → current architecture (as a diagram) → what was in progress before you left → next steps, opened by a drift check against the agreed direction.
- `scripts/session_digest.py`: reads your local Claude Code transcripts, works out how long you were away, matches terse replies ("go with the recommendation") to the question they answered, flags your explicit corrections, and shows the latest compaction summary and any work still in progress. `--list-projects` lists recently active projects.
- `scripts/draw_diagram.py`: renders the architecture diagram to PNG from a small JSON spec (automatic row layout or exact coordinates), with Chinese fonts handled.
- Installs as a Claude Code plugin (`project-recap@recap-skill`) or as a plain personal skill.
