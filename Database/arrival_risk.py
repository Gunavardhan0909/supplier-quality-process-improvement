"""Exact conditional distribution under a uniform permutation of the 60 example files."""

import csv, sqlite3
from collections import defaultdict
from pathlib import Path
from math import comb

BASE = Path(__file__).resolve().parent


def distribution(weeks, holds, capacity):
    """State tracks assigned additional holds, outstanding minutes and peak backlog."""
    if holds < 0 or holds > sum(weeks) or capacity < 0:
        raise ValueError("Check inputs")
    states = {(0, 0, 0): 1}
    left = sum(weeks)
    for n in weeks:
        left -= n
        next_states = defaultdict(int)
        for (used, backlog, peak), ways in states.items():
            for extra in range(max(0, holds - used - left), min(holds - used, n) + 1):
                end = max(0, backlog + 3 * n + 20 * extra - capacity)
                next_states[used + extra, end, max(end, peak)] += ways * comb(n, extra)
        states = next_states
    if sum(states.values()) != comb(sum(weeks), holds):
        raise ValueError("Allocation mismatch")
    return states


def risk(weeks, holds, capacity):
    states = distribution(weeks, holds, capacity)
    total = sum(states.values())

    def prob(test):
        return round(
            sum(n for (_, end, peak), n in states.items() if test(end, peak)) / total, 7
        )

    peak_counts = defaultdict(int)
    for (_, end, peak), n in states.items():
        peak_counts[peak] += n
    cumulative = 0
    for p95, n in sorted(peak_counts.items()):
        cumulative += n
        if 100 * cumulative >= 95 * total:
            break
    return [
        capacity,
        total,
        prob(lambda end, peak: peak == 0),
        prob(lambda end, peak: end == 0),
        p95,
    ]


def main():
    db = sqlite3.connect(
        (BASE / "Supplier_Quality.sqlite").as_uri() + "?mode=ro", uri=True
    )
    data = db.execute(
        "SELECT lots,added FROM qWeeklyCapacity WHERE capacity=110 ORDER BY WeekNo"
    ).fetchall()
    db.close()
    weeks, added = zip(*data)
    with (BASE.parent / "Data/ArrivalRisk.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            "minutes placements probability_no_rollover probability_clear_at_end p95_peak_backlog_minutes".split()
        )
        for cap in range(80, 231, 10):
            writer.writerow(risk(weeks, sum(added), cap))


if __name__ == "__main__":
    main()
