# CSV export • Friday handoff

*A sample conversation for a solo developer's side project.*

**Developer** — Someone clicks Export once. The request times out, so they don't know if the job was queued. We still want them to be able to export the same report again later.

**Agent** — Two choices:

1. Make the timeout longer and leave retries to the user.
2. Retry once with the same request ID. The server should return the original job ID on replay. A new click gets a fresh request ID.

**Developer** — Go with option 2. Keep the worker as it is.

**Friday note** — Added retry on timeout. The export finishes in the demo. Next up: polish the download button.
