"""One-record-at-a-time replay of a proposed human review queue. No plant connection."""

from load import RELEASE, ingest
from monitor import cases
import sqlite3


def shadow(records):
    active = None
    last = 0
    for i, day, condition, flag in records:
        if i != last + 1 or flag not in (0, 1):
            raise ValueError("Stop and reconcile the incoming sequence")
        last = i
        if not flag:
            active = None
            continue
        if active is None or (day, condition) != active:
            active = day, condition
            start = i
        event = {0: "Open", 2: "Escalate"}.get(i - start, "Link")
        yield i, start, event


def verify():
    db = sqlite3.connect(":memory:")
    ingest(db)
    events = list(
        shadow(
            db.execute(
                "SELECT cycle_id,day,recipe,needs_review FROM reading WHERE batch=? ORDER BY cycle_id",
                (RELEASE,),
            )
        )
    )
    links = [(i, row[4]) for row in cases(db) for i in range(row[4], row[5] + 1)]
    if [(i, key) for i, key, _ in events] != links:
        raise ValueError("Batch and streaming links disagree")
    if [i for i, _, e in events if e == "Escalate"] != [
        r[8] for r in cases(db) if r[8] is not None
    ]:
        raise ValueError("Escalation mismatch")
    print(
        len(events),
        "linked cycles,",
        sum(e == "Open" for _, _, e in events),
        "openings,",
        sum(e == "Escalate" for _, _, e in events),
        "escalations",
    )
    db.close()


if __name__ == "__main__":
    verify()
