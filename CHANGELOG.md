# Changelog

## 1.2.0 — 2026-12-26

- Install Recap as a native DeepSeek Harness bundle with a bilingual skill and a current-session evidence tool.
- Recover the options behind short replies, see event numbers and flag breaks of four hours or longer. A new session can start from a handoff and repository files.
- Add a reproducible bookstore example to the English landing page and keep the full Chinese guide one click away.
- Add offline registration, privacy, failure and pairing tests.

## 1.1.0 — 2026-11-29

- The skill's instructions, templates, worked example, script comments and digest output are now in English. The Chinese trigger phrases and Chinese writing guidance stay, and recap still answers in the language you ask in.
- Templates moved to `skills/recap/assets/templates/`, following the standard Agent Skills layout (`scripts/`, `references/`, `assets/`).
- `references/diagram-example.json` is now the English example; the Chinese one lives at `docs/diagram-example.zh.json`.
- Clarified that the offer to create `docs/RECAP.md` comes in one sentence just before the closing question, so a brief still ends with a single question.

## 1.0.0 — 2026-11-29

First public release.

- Five-part brief: what the project is → philosophy → current architecture (as a diagram) → what was in progress before you left → next steps, opened by a drift check against the agreed direction.
- `scripts/session_digest.py`: reads your local Claude Code transcripts, works out how long you were away, matches terse replies ("go with the recommendation") to the question they answered, flags your explicit corrections, and shows the latest compaction summary and any work still in progress. `--list-projects` lists recently active projects.
- `scripts/draw_diagram.py`: renders the architecture diagram to PNG from a small JSON spec (automatic row layout or exact coordinates), with Chinese fonts handled.
- Installs as a Claude Code plugin (`project-recap@recap-skill`) or as a plain personal skill.
