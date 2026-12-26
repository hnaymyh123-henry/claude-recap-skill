# Can I ship CSV export this weekend?

**One click can still queue two exports.** The retry succeeds, but the server creates a new job for each attempt.

## What we agreed

In the [Friday handoff](retry-handoff.md), option 2 meant one job per click. A retry should return the original job ID. A deliberate second click should start a new export of the same report.

## What is in the code

- [The client](retry_demo.py) retries once with the same request ID after a timeout.
- The server calls `enqueue()` before a reply can be lost. It always appends a job. No lookup uses the request ID.
- The handoff calls the export finished. The demo models queueing only. There is no evidence here about a deployed worker or a real download.

## Where to pick up

Before changing the button, write a regression test for a lost reply after enqueue. Assert that retrying A returns job 1 and leaves one queued job. Then click B for the same report and expect job 2. This catches a fix that accidentally blocks legitimate repeat exports.

## Reproduce it

Run `python docs/retry_demo.py` from the repository root. The demo uses only in-memory sample data. Running this check is separate from asking Recap to read the code.

```text
Client received job 2
Jobs after one click: [('click-A', 1), ('click-A', 2)]
Jobs after a second click: [('click-A', 1), ('click-A', 2), ('click-B', 3)]
```

This is a worked example of a brief. The code deliberately retains the bug so you can reproduce it.
