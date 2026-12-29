"""Evaluate a preplanned independent receiving pilot. No automatic release or closure."""

import argparse, csv, json, math, sqlite3
from pathlib import Path

HEADER = "case_id,independent_group,rule_version,operator_code,reviewer_code,screen,confirmed,evidence_code,review_minutes".split(
    ","
)
DDL = """CREATE TABLE observation(
    case_id TEXT PRIMARY KEY, independent_group TEXT UNIQUE NOT NULL, rule_version TEXT NOT NULL,
    operator_code TEXT, reviewer_code TEXT CHECK(reviewer_code<>operator_code),
    screen TEXT CHECK(screen IN ('Hold','Review')),
    confirmed TEXT CHECK(confirmed IN ('Gap','Complete')),
    evidence_code TEXT, review_minutes REAL CHECK(review_minutes>0)
)"""
QUERY = """SELECT COUNT(DISTINCT rule_version), COUNT(*),
    COUNT(*) FILTER (WHERE confirmed='Gap'),
    COUNT(*) FILTER (WHERE confirmed='Gap' AND screen='Review'),
    COUNT(*) FILTER (WHERE confirmed='Complete' AND screen='Hold'),
    SUM(review_minutes) FROM observation"""


def evaluate(rows, tolerance):
    if not 0 <= tolerance <= 1:
        raise ValueError("Set a fraction between 0 and 1 before sampling")
    db = sqlite3.connect(":memory:")
    try:
        db.execute(DDL)
        with db:
            for r in rows:
                if set(r) != set(HEADER) or any(
                    not (v or "").strip() for v in r.values()
                ):
                    raise ValueError("Incomplete pilot inputs")
                fields = [r[k].strip() for k in HEADER]
                for j in [0, 1, 3, 4]:
                    fields[j] = fields[j].casefold()
                fields[-1] = float(fields[-1])
                if not math.isfinite(fields[-1]):
                    raise ValueError("Invalid time")
                db.execute("INSERT INTO observation VALUES (?,?,?,?,?,?,?,?,?)", fields)
        versions, n, gaps, miss, extra, minutes = db.execute(QUERY).fetchone()
        if versions > 1:
            raise ValueError("Analyze each rule version separately")
        bound = -math.expm1(math.log(0.05) / gaps) if gaps and not miss else None
        false_rate = extra / (n - gaps) if n > gaps else None
        if miss:
            outcome = "STOP - investigate every miss"
        elif false_rate is not None and false_rate > tolerance:
            outcome = "REVIEW - unnecessary holds exceed plan"
        elif bound is None or bound > 0.05 or false_rate is None:
            outcome = "INCOMPLETE - collect independent evidence"
        else:
            outcome = "PRESENT FOR HUMAN REVIEW - verify sampling and cost"
        return dict(
            records=n,
            confirmed_gaps=gaps,
            misses=miss,
            upper95_zero_miss=bound,
            complete=n - gaps,
            unnecessary_holds=extra,
            observed_unnecessary_fraction=false_rate,
            planned_max_unnecessary_fraction=tolerance,
            total_review_minutes=minutes,
            decision=outcome,
        )
    finally:
        db.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("csv_path", type=Path)
    p.add_argument("--hold-limit", required=True, type=float)
    args = p.parse_args()
    with args.csv_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADER:
            raise ValueError("Use the original template headers")
        print(json.dumps(evaluate(reader, args.hold_limit), indent=2))
