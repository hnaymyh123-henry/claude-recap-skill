# recap — a project re-entry briefing skill for Claude Code

English | [简体中文](./README.zh.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-compatible-blue)](https://claude.com/claude-code)
[![Agent Skill](https://img.shields.io/badge/type-Agent%20Skill-purple)](https://code.claude.com/docs/en/skills)

You step away from a project for a day or two. When you come back, you no longer remember what you decided with Claude, why the architecture looks the way it does, or whether the work is still heading where you agreed. **recap** answers that in about one screen: the big picture first, then what changed and where to go next.

Just say **"recap the project"** (or **"帮我 recap 一下项目"**) in any Claude Code session.

---

## Why recap?

Long Claude Code sessions run for days and get compacted many times. recap was built from a review of hundreds of real prompts in sessions like that, and it targets the ways ordinary status updates fail:

| Ordinary status update | recap |
|---|---|
| Opens with progress and internal codes (`run-12`, `D-07`) | Opens with what the project is and why it exists |
| Decisions made with replies like "go with the recommendation" are lost | Each short reply is matched to the question it answered |
| You notice drift yourself, a day late | Every brief opens its next steps with a drift check against the agreed direction |
| Architecture told as a history lesson | The current architecture as a diagram, with recent changes marked |
| Two screens of detail | About one screen, in plain language |

## What you get

Five parts, always in this order:

1. **What this project is**: the roles, what each one does, where it runs.
2. **Philosophy**: one paragraph that quotes your own words. It is the yardstick for drift.
3. **Current architecture**: a top-down text diagram that shows up anywhere, plus an optional PNG.
4. **What we were doing before you left**: two to four items, with honest status.
5. **Next steps**: a drift check first, then two or three directions with their costs and a recommendation.

It adapts to how you ask. "Walk me through the architecture" gets the same five parts in more depth. "Write a handoff for Codex" adds a copy-paste prompt for the next agent. Coming back after a long break and typing only "continue" gets a three-line recap before work resumes.

<details>
<summary>Example brief (fictional project)</summary>

> *As of 03-13 20:40. You were last here at 03-12 22:10; since then the agents started collecting reviews and the rehearsal reached day 9.*
>
> **What this project is.** ShelfMind lets AI agents run restocking and pricing for a small online bookstore, tracked on a simulated ledger. A scout agent finds titles worth restocking; a manager agent reads the ledger every morning, sets orders and prices, and writes down its call for the week. Nightly jobs pull the data and the agents wake up in the cloud each morning, so your laptop can stay off.
>
> **Philosophy.** Let the agents adjust from real daily sales instead of replaying last year's data. In your words (03-11): "let it learn from what actually sells each day, not from simulations." So progress is judged on live results only, and we supply facts and tools, not decisions.
>
> **Current architecture.**
>
> ```
> External data: shop orders, customer reviews (new), search terms (new)
>   │ nightly jobs pull orders, collect reviews, settle the ledger
>   ▼
> Private repo: orders, reviews, ledger, daily calls
>   │ every morning at 8:00 the cloud agents wake up
>   ▼
> Manager ⇄ Scout (reviews not readable yet)
>   │ submit orders and prices
>   ▼
> Nightly jobs settle on real sales
> ```
>
> One loop a day: data and settlement at night, decisions in the morning. The parts marked "new" came from your 03-12 request to use every kind of data. The rehearsal runs last month through the same loop for 14 days before going live.
>
> **What we were doing before you left.**
> - Review and search-term collection: live since 03-12, but the manager can't read the text yet.
> - Rehearsal: day 9 of 14. It switches to live automatically after tonight, and its numbers aren't used for decisions.
>
> **Next.** One gap against the philosophy: reviews are collected but never reach the manager, so its daily calls still see only sales numbers. And today's rounds went into the rehearsal rather than the live loop.
> 1. Wire reviews into the manager's inputs (recommended). Build it on a branch so tonight's run is untouched.
> 2. Run live for a week first to get a baseline, knowing the calls stay sales-only.
>
> Which way next?

</details>

The optional PNG for the same project:

![Example architecture diagram](docs/example-architecture.en.png)

## How it works

```
"recap the project"
  │
  ├─ 1. Read the project's own notes (DECISIONS, TAKEOVER, README, …) and the git log
  ├─ 2. scripts/session_digest.py reads your local Claude Code transcripts (~/.claude/projects):
  │      • how long you were away, and what the AI did meanwhile
  │      • every decision, matched to the question it answered
  │      • your explicit corrections, the latest compaction summary, work still in progress
  ├─ 3. Think before writing: philosophy → current architecture → in-flight work → drift check
  └─ 4. Write the five-part brief; optionally render the diagram with scripts/draw_diagram.py
```

recap is read-only. It never edits your project during a recap. It can keep a small ledger at `docs/RECAP.md`, but only if you say yes the first time it asks.

## Install

### Option A: Claude Code plugin

```text
/plugin marketplace add hnaymyh123-henry/claude-recap-skill
/plugin install project-recap@recap-skill
```

Or in one step (Claude Code 2.1.275 or later):

```text
/plugin install project-recap --marketplace hnaymyh123-henry/claude-recap-skill
```

Installed as a plugin, the skill is listed as `/project-recap:recap`. It still triggers from natural language.

### Option B: personal skill (manual)

macOS / Linux:

```bash
git clone https://github.com/hnaymyh123-henry/claude-recap-skill.git
cp -r claude-recap-skill/skills/recap ~/.claude/skills/recap
```

Windows (PowerShell):

```powershell
git clone https://github.com/hnaymyh123-henry/claude-recap-skill.git
Copy-Item -Recurse claude-recap-skill\skills\recap "$HOME\.claude\skills\recap"
```

Copy only `skills/recap`, not the whole repository. Pick one option; installing both gives you two copies of the skill.

### Optional: make the trigger deterministic

Add this line to `~/.claude/CLAUDE.md` so every session uses recap when you ask:

```markdown
When I say "recap the project" (or "帮我 recap 一下项目"), use the recap skill and answer with its five-part brief.
```

## Usage

| You say | You get |
|---|---|
| "recap the project", "catch me up", "where are we?" | The five-part brief |
| "what needs my decision?" | A direct answer first, then the brief |
| "walk me through the architecture" | The same five parts in more depth |
| "write a handoff for Codex" | The brief plus a copy-paste prompt for the next agent |
| "continue" after a long break | A three-line recap, then the work continues |

Outside a project folder, recap lists your recently active projects and asks which one you mean.

## Requirements

- Claude Code (the CLI or the desktop app's Code tab). recap reads local transcripts, so it does not work in claude.ai web chats.
- Python 3.8+. The digest uses the standard library only.
- Optional: `matplotlib` for PNG diagrams (`pip install matplotlib`). Chinese labels use the first font found among Microsoft YaHei, PingFang SC, Noto Sans CJK SC and others.

## Privacy

Everything runs on your machine. The digest reads `~/.claude/projects` and writes its output to your system temp folder. The skill uploads nothing.

## Repository layout

```
.claude-plugin/
  marketplace.json     # makes this repository a plugin marketplace
  plugin.json          # plugin metadata
skills/recap/
  SKILL.md             # the skill: workflow and writing rules
  assets/templates/    # brief, deep, handoff, and the RECAP ledger
  scripts/
    session_digest.py  # transcript digest, decision reconstruction, --list-projects
    draw_diagram.py    # JSON spec → PNG architecture diagram
  references/          # a worked example (fictional) and a diagram spec
docs/                  # images for this README, plus the Chinese diagram spec
```

## Notes and limitations

- The instructions are in English, with Chinese trigger phrases and Chinese writing guidance built in. recap answers in the language you ask in.
- Decision reconstruction works best on transcripts from recent Claude Code versions, where per-turn wrap-ups and multiple-choice answers are recognised. Older transcripts fall back to the last question in each reply.

## License

[MIT](LICENSE)
