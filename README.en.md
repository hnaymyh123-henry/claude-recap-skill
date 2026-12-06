# Recap · Where did we leave off?

You come back to a repo and find a note saying “review collection is live.” Last week you asked the restocking agent to use customer reviews. Is it actually reading them?

**A Recap brief from ShelfMind, a fictional bookstore**

| Your question | What Recap found |
| --- | --- |
| What did we decide? | Use both sales and customer reviews to decide what to restock. |
| What shipped? | The nightly job saves reviews. The morning restocking job still reads only sales and the ledger. |
| Where do I pick up? | Connect reviews to the restocking job on a separate branch so tonight’s rehearsal can run as planned. |

[Install in Claude Code](#claude-code-installation) · [Use in Cursor or Codex](#use-in-cursor-or-codex) · [简体中文](README.md)

## Use in Cursor or Codex

Put the [recap skill directory](skills/recap/) in your workspace at `skills/recap/`. Open the project, share the relevant handoff notes or chat export, and ask:

> Follow skills/recap/SKILL.md. Here are last week’s handoff notes. Check them against this workspace. Which decisions made it into the code, and what should I pick up today?

With project files alone, Recap can report progress and flag decisions whose rationale is missing. Claude Code can also read local transcripts for the project automatically.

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

## How the optional Claude Code transcript integration works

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

## Claude Code installation

### Claude Code plugin

```text
/plugin marketplace add hnaymyh123-henry/claude-recap-skill
/plugin install project-recap@recap-skill
```

Or in one step (Claude Code 2.1.275 or later):

```text
/plugin install project-recap --marketplace hnaymyh123-henry/claude-recap-skill
```

Installed as a plugin, the skill is listed as `/project-recap:recap`. It still triggers from natural language.

### Claude Code personal skill (manual)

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

Outside a project folder, name the project or supply its materials. The Claude Code integration can also list recent local projects.

## Requirements

- An agent with access to the skill instructions and the relevant project materials. Automatic transcript discovery is specific to local Claude Code sessions.
- Python 3.8+ for the optional Claude Code digest script. It uses the standard library only.
- Optional: `matplotlib` for PNG diagrams (`pip install matplotlib`). Chinese labels use the first font found among Microsoft YaHei, PingFang SC, Noto Sans CJK SC and others.

## Privacy

The optional local digest script reads `~/.claude/projects` and writes its output to your system temp folder. The agent uses the materials you make available to it.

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
