"""Offline counterfactual. Count potential case openings and replay a weight chart."""

import csv, sqlite3, statistics
from itertools import groupby
from load import BASE, ingest

OUT = BASE / "results"


def write(file, header, data):
    with (OUT / file).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(data)


def cases(db):
    return db.execute((BASE / "monitor.sql").read_text()).fetchall()


def chart(rows, boundary=5291):
    # Estimate only on the first 250 IDs of reference_03. Do not bridge missing weights.
    fit = [(i, v) for i, v in rows if i <= boundary]
    center = statistics.mean(v for i, v in fit if v is not None)
    ranges = [
        abs(b - a)
        for (i, a), (j, b) in zip(fit, fit[1:])
        if i + 1 == j and a is not None and b is not None
    ]
    sigma = statistics.mean(ranges) / 1.128
    if sigma <= 0:
        raise ValueError("Insufficient variation for limits")
    lo, hi = center - 3 * sigma, center + 3 * sigma
    return [
        [
            i,
            "Fit" if i <= boundary else "Replay",
            v,
            round(center, 6),
            round(lo, 6),
            round(hi, 6),
            "Unknown" if v is None else "Signal" if not lo <= v <= hi else "Within",
        ]
        for i, v in rows
    ]


def main():
    OUT.mkdir(exist_ok=True)
    db = sqlite3.connect(":memory:")
    ingest(db)
    alarms = cases(db)
    write(
        "cases.csv",
        "case_id day condition first_cycle last_cycle zero_count missing_traces escalate_at",
        [row[1:] for row in alarms],
    )
    summary = db.execute(
        "SELECT recipe,cycles,zero_rows,missing_traces,both_flags,positive_rows,round(positive_mean,5) FROM coverage ORDER BY zero_rows DESC,recipe"
    ).fetchall()
    write(
        "conditions.csv",
        "condition cycles zero_count missing_traces both_flags positives positive_mean",
        summary,
    )
    parts = db.execute(
        "SELECT cycle_id,usable_weight FROM reading WHERE recipe='reference_03' ORDER BY cycle_id"
    ).fetchall()
    signals = chart(parts)
    write("reference_chart.csv", "cycle phase weight center lcl ucl status", signals)
    policies = []
    for name, flag in [("Jun05-11", False), ("Jun12-14", True)]:
        subset = [r for r in alarms if (r[2] >= "2024-06-12") == flag]
        rows = sum(r[6] for r in subset)
        linked = sum(r[6] for r in subset if r[8] is not None)
        n = db.execute(
            "SELECT count(*) FROM reading WHERE (day>='2024-06-12')=?", (flag,)
        ).fetchone()[0]
        policies.append(
            [
                name,
                n,
                rows,
                len(subset),
                sum(r[8] is not None for r in subset),
                rows - linked,
            ]
        )
    write(
        "replay.csv",
        "period cycles per_row_cases grouped_cases three_or_more short_run_rows",
        policies,
    )
    db.close()
    print("Case comparison", policies)
    print("Reference limits", signals[0][3:6])
    for phase, g in groupby(signals, key=lambda r: r[1]):
        group = list(g)
        print(
            phase,
            len(group),
            sum(r[6] == "Signal" for r in group),
            sum(r[6] == "Unknown" for r in group),
        )


if __name__ == "__main__":
    main()
