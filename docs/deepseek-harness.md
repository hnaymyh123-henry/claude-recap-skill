# Recap for DeepSeek Harness

Recap adds a skill called `recap` and a read-only tool called `recap_evidence`. Both register with the host through a Cordis bundle. There is no build step, account, background collector or separate API key for Recap.

## Install

Use the [Harness CLI](https://github.com/deepseek-ai/deepseek-harness) and pnpm. The target versions for this release are DSH 0.3.0-rc.5 and 0.4.0-alpha.1. The host is in preview, so check compatibility before upgrading.

```sh
dsh plugin --profile web add github:hnaymyh123-henry/claude-recap-skill#v1.2.0
dsh web --dump-config
```

Look for `dsh-plugin-recap`. Restart the Web profile with `dsh web`. If you use another profile, substitute its name in both commands. Avoid installing a second project skill called `recap` in the same workspace. A profile may prioritize a workspace copy.

**Local install** from the directory containing a trusted checkout works without a release tag.

```sh
dsh plugin --profile web add ./claude-recap-skill
```

## Try a decision in two turns

1. In a new test session, ask “Give me two choices for ranking bookstore stock. Make option 1 sales only and option 2 sales plus reviews. Just describe the options.”
2. Reply “Go with option 2. Record nothing and make no edits.”
3. Ask “Use recap and recap_evidence. What did I choose? Cite the event numbers. Do we know whether it shipped?”

The brief should point back to the two options, identify sales plus reviews and leave implementation unverified. To check a real implementation gap, open this repository and ask the agent to compare [the handoff](shelfmind/HANDOFF.md) with [the ranking code](shelfmind/jobs.py). The collection job saves reviews, while the ranking code ignores them. Compare with the [sample answer](shelfmind/BRIEF.md).

## Evidence boundaries

- On a tool call, the plugin uses `exec.agent.session.readEvents` on at most 512 recent events after any inherited fork prefix. It returns up to six human messages paired with candidate preceding assistant excerpts, the latest following assistant text if present, and the last gap of at least four hours within that window.
- The tool accepts no arguments. It cannot select other session IDs or paths. Pre-compaction events in the current session can reappear. A new session needs files, a handoff or other separately authorized sources. The tool does not scan session databases.
- Only text blocks from human prompts and model messages are eligible. System messages, synthetic prompts, reasoning blocks, tool results and attachment blocks are excluded. A preceding excerpt is evidence of what was said. It does not establish consent, execution or deployment.
- The plugin makes no network calls. Excerpts enter the host conversation and may be sent to your configured model provider or logged by the host. Common credential patterns are filtered on a best-effort basis. Avoid using it on sensitive conversations. For a files-only review, specify the exact evidence files and ask the agent to skip session tools.
- A recap is read-only by default. The agent asks before creating a persistent decision log.

## Verify or remove

Run `npm test` in a checkout to exercise the plugin with synthetic DSH events. Run `npm pack --dry-run` to inspect what the bundle ships. The project uses plain JavaScript and no runtime npm dependencies.

```sh
dsh plugin --profile web remove dsh-plugin-recap
```

Restart that profile. If installation fails, report the CLI version, profile type, OS and a sanitized error in [Issues](https://github.com/hnaymyh123-henry/claude-recap-skill/issues). Please leave session transcripts and credentials out of bug reports.

[Plugin implementation](../dsh/index.js) · [Evidence tool](../dsh/evidence.js) · [Harness bundle guide](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/develop/basic/publish.md)
