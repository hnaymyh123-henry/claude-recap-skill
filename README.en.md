<p align="center">
  <b>English</b> · <a href="./README.zh.md">简体中文</a> &nbsp;
  <a href="#install-in-claude-code">Claude Code</a> · <a href="#install-the-skill-in-pi-codex-or-cursor">Pi / Codex / Cursor</a> · <a href="./LICENSE">MIT</a>
</p>

# <img src="assets/recap.svg" width="36" alt=""> Recap · Where did we leave off?

**You have an hour to work on your side project. Last Friday’s note says “added retries.” Can you ship CSV export?**

Recap helps you pick up a project after a break. It finds the decision behind a short reply like “go with option 2,” checks the code and gives you one next step.

> **Agreed** · Retrying a timed-out export should return the same job ID.  
> **Found** · The client retries with the same request ID. The server still queues a second job.  
> **Next** · Test a lost response after the server accepts the first job.

[Try it in a fresh session](#try-it-with-a-sample-project) · [Read the example brief](docs/retry-brief.md) · [See the code](docs/retry_demo.py)

## Install the skill in Pi, Codex or Cursor

Run this in your project and choose your agent. For Pi, append `-a pi`.

```sh
npx skills add hnaymyh123-henry/claude-recap-skill --skill recap
```

Ask **“Use recap to compare our handoff with the code. Where should I pick up?”** This installs the portable skill. [Supported agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) · [Skills CLI telemetry](https://skills.sh/docs/faq)

## Try it with a sample project

Open this repository in your coding agent. Give it just the [Friday handoff](docs/retry-handoff.md) and [the export code](docs/retry_demo.py). No private chat history is needed.

```text
Use skills/recap/SKILL.md. Only use docs/retry-handoff.md and docs/retry_demo.py
as project evidence. What did option 2 mean? Can I ship CSV export?
Give me one test to write before I touch the UI.
```

To check the answer yourself, run `python docs/retry_demo.py` from the repository root. The sample uses Python’s standard library and an in-memory queue.

```text
Client received job 2
Jobs after one click: [('click-A', 1), ('click-A', 2)]
```

One click produced **two jobs**. Try a second click and you’ll see a third job. The [worked brief](docs/retry-brief.md) explains why a second intentional click matters when testing a fix.

<details>
<summary>Another example · Watch a Codex walkthrough</summary>

![Codex walkthrough showing the decision, code, a separate ratings check, and the next step.](docs/media/preview-codex.gif)

[Watch the illustrated introduction with sound · 36s](https://raw.githubusercontent.com/hnaymyh123-henry/claude-recap-skill/main/docs/media/pick-up-en.mp4)

| Question | What Recap found |
| --- | --- |
| What was option 2? | In the [planning chat](docs/shelfmind/HANDOFF.md), the owner chose to use both sales and reviews. |
| What does the code do? | The [nightly job](docs/shelfmind/jobs.py#L4-L6) saves reviews. The [morning job](docs/shelfmind/jobs.py#L9-L16) reads sales and stock levels, then ranks books by sales alone. |
| Where should I start? | On a separate branch, add a test where ratings should change the ranking. Tonight’s rehearsal can still run. |

<details>
<summary><strong>Check it yourself</strong> · What happens if you swap the ratings?</summary>

Run the example from the repository root. It uses only the Python standard library and fictional data in memory.

```bash
python docs/shelfmind/check.py
```

| Atlas rating | Fern rating | Restock order |
| --- | --- | --- |
| 1 | 5 | Atlas, Fern |
| 5 | 1 | Atlas, Fern |

With sales and inventory held constant, flipping both ratings leaves the order unchanged. The walkthrough shows this as a separate check. Recap reads the project without running experiments by default.

</details>

</details>

## Use in Codex or Cursor

Copy the entire [skills/recap directory](skills/recap/) into your workspace at `skills/recap/`. Include relevant handoff notes or a chat export, then ask your agent.

```text
Follow skills/recap/SKILL.md. Check our last decisions against the code.
What shipped, and where should I pick up today?
```

With files alone, Recap reports what it can verify and flags missing reasons for decisions.

## Install in Claude Code

Run these two commands in Claude Code.

```text
/plugin marketplace add hnaymyh123-henry/claude-recap-skill
/plugin install project-recap@recap-skill
```

Then say “Recap the project” or type `/project-recap:recap`.

<details>
<summary>Manual installation as a personal Claude Code skill</summary>

Choose either the plugin or the personal skill to avoid duplicate entries.

**macOS or Linux**

```bash
git clone https://github.com/hnaymyh123-henry/claude-recap-skill.git
mkdir -p ~/.claude/skills
cp -r claude-recap-skill/skills/recap ~/.claude/skills/
```

**Windows PowerShell**

```powershell
git clone https://github.com/hnaymyh123-henry/claude-recap-skill.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse claude-recap-skill\skills\recap "$HOME\.claude\skills"
```

</details>

## Other ways to ask

| Ask | Get |
| --- | --- |
| Where did we leave off? | Project goals, decisions, current architecture, work in progress, and next steps. |
| What needs my decision? | The decision first, followed by the context you need. |
| Walk me through the architecture. | A deeper look at how data flows, what changed, and why. |
| Write a handoff for Codex. | The brief plus a prompt for the next agent. |
| Continue, after a long break. | Three lines on what changed, where things stand, and what comes next before work resumes. |

<details>
<summary>See the architecture of the full ShelfMind example</summary>

The larger example also covers scouting, pricing, and a simulated ledger. Recap includes a text diagram in the brief. Install `matplotlib` if you also want a PNG.

![ShelfMind data flow from nightly collection to morning restocking and pricing](docs/example-architecture.en.png)

</details>

## Evidence and privacy

Recap reads project notes, looks for decisions in available conversations or supplied chat exports, then checks files and Git changes. It keeps sources separate. An isolated “yes” with no preceding question stays unresolved.

Claude Code can use the [optional local digest script](skills/recap/scripts/session_digest.py) to read project transcripts under `~/.claude/projects`. The script requires Python 3.8 or later, starts at the most recent break of at least four hours by default, and writes the digest to the system temp directory. In Codex and Cursor, share the relevant project context with your agent.

Recap asks before creating a persistent `docs/RECAP.md` decision log.

[Skill](skills/recap/SKILL.md) · [Workflow](skills/recap/references/workflow.md) · [Templates](skills/recap/assets/templates/) · [Full example](skills/recap/references/example.md) · [MIT license](LICENSE)
