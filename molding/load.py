"""Transactional SQLite import. The same source cannot be counted twice."""

import csv, gzip, hashlib, io, math, sqlite3
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
RELEASE = "zenodo-17240390-lower"
EXPECTED = "3b9bf9ae8c2615f304c552c4bc97d9904eeffa47ec0fd8db8c219dd7df366bbb"


def create(db):
    db.executescript((BASE / "schema.sql").read_text())


def load_rows(db, batch, digest, rows):
    if not rows:
        raise ValueError("Empty batch")
    with db:
        found = db.execute(
            "SELECT input_hash,row_count FROM source WHERE batch=?", (batch,)
        ).fetchone()
        if found:
            if found != (digest, len(rows)):
                raise ValueError("Conflicting reimport")
            return False
        db.execute("INSERT INTO source VALUES (?,?,?)", (batch, digest, len(rows)))
        db.executemany(
            "INSERT OR IGNORE INTO condition_name VALUES (?)", [(r[1],) for r in rows]
        )
        db.executemany(
            "INSERT INTO cycle VALUES (?,?,?,?,?,?,?)", [(batch, *r) for r in rows]
        )
        count, first, last = db.execute(
            "SELECT COUNT(*),MIN(cycle_id),MAX(cycle_id) FROM cycle WHERE batch=?",
            (batch,),
        ).fetchone()
        if (count, first, last) != (len(rows), 1, len(rows)):
            raise ValueError("Check cycle continuity")
    return True


def ingest(db):
    create(db)
    body = gzip.decompress((BASE / "data/cycles.csv.gz").read_bytes())
    digest = hashlib.sha256(body).hexdigest()
    if digest != EXPECTED:
        raise ValueError("Changed release")
    rows = []
    for r in csv.DictReader(io.StringIO(body.decode())):
        w = float(r["weight"])
        if not math.isfinite(w):
            raise ValueError("Non-finite weight")
        rows.append(
            (
                int(r["cycle"]),
                r["condition"],
                datetime.strptime(r["day"], "%d.%m.%Y").date().isoformat(),
                w,
                int(r["trace_missing"]),
                int(r["Q304"]),
            )
        )
    return load_rows(db, RELEASE, digest, rows)


if __name__ == "__main__":
    db = sqlite3.connect(BASE / "molding.db")
    print("Loaded" if ingest(db) else "Already present", RELEASE)
    print("Cycles, conditions, positive, zero, zero and missing trace")
    print(
        db.execute(
            "SELECT sum(cycles),count(*),sum(positive_rows),sum(zero_rows),sum(both_flags) FROM coverage WHERE batch=?",
            (RELEASE,),
        ).fetchone()
    )
    db.close()
