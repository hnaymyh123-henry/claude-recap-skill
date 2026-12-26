"""Reproduce a lost response in a toy CSV export service. Python 3.8+, no I/O."""

from typing import List, Tuple

# Each entry stands for a queued task. No real files or workers are involved.
jobs: List[Tuple[str, int]] = []


def enqueue(request_id: str) -> int:
    job_id = len(jobs) + 1
    jobs.append((request_id, job_id))
    return job_id


def post_export(request_id: str, lose_reply: bool = False) -> int:
    job_id = enqueue(request_id)
    if lose_reply:
        # The server accepted the work before the client timed out.
        raise TimeoutError("response lost")
    return job_id


def export_click(request_id: str, lose_reply: bool = False) -> int:
    try:
        return post_export(request_id, lose_reply)
    except TimeoutError:
        return post_export(request_id)


if __name__ == "__main__":
    result = export_click("click-A", lose_reply=True)
    print(f"Client received job {result}")
    print(f"Jobs after one click: {jobs}")
    export_click("click-B")
    print(f"Jobs after a second click: {jobs}")
