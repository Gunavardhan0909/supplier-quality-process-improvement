"""Historical semiconductor line-test study. Run from any folder with Python 3.12."""

import csv
import hashlib
import math
import sqlite3
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.stats import binom, false_discovery_control, mannwhitneyu

BASE = Path(__file__).resolve().parent
DIGEST = "eea568baf3c2229096d7d294cf0b096b5502bd96d92c0b80a65b84714059be8e"


def write(name, header, rows):
    with (BASE / "outputs" / name).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def source():
    path = BASE / "SECOM.zip"
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError(
            "Unexpected UCI archive. Do not join measurements until source version is reconciled."
        )
    with ZipFile(path) as z:
        x = np.loadtxt(z.open("secom.data"))
        labels = list(
            csv.reader(z.read("secom_labels.data").decode().splitlines(), delimiter=" ")
        )
    # The distributed numeric matrix has 590 columns. Row order is the only join key.
    if x.shape != (len(labels), 590) or len(labels) != 1567:
        raise ValueError("Unexpected dimensions")
    stamps = [datetime.strptime(s, "%d/%m/%Y %H:%M:%S") for _, s in labels]
    y = np.array([int(a) for a, _ in labels])
    if set(y) != {-1, 1} or (y == 1).sum() != 104:
        raise ValueError("Unexpected test labels")
    return x, stamps, y == 1


def wilson(k, n):
    z = 1.95996398454
    q = k / n
    d = 1 + z * z / n
    mid = (q + z * z / (2 * n)) / d
    h = z * math.sqrt((q * (1 - q) + z * z / (4 * n)) / n) / d
    return round(max(0, mid - h), 6), round(min(1, mid + h), 6)


def variation(x, stamps, fail, cal):
    db = sqlite3.connect(":memory:")
    db.execute(
        "CREATE TABLE test(row_no INTEGER PRIMARY KEY, stamp TEXT, failed INTEGER CHECK(failed IN (0,1)), missing INTEGER)"
    )
    db.executemany(
        "INSERT INTO test VALUES(?,?,?,?)",
        [
            (i + 1, d.isoformat(), int(f), int(np.isnan(row).sum()))
            for i, (d, f, row) in enumerate(zip(stamps, fail, x))
        ],
    )
    sql = (BASE / "yield.sql").read_text()
    days = db.execute(sql).fetchall()
    months = db.execute(
        "SELECT substr(stamp,1,7),count(*),sum(failed) FROM test GROUP BY 1 ORDER BY 1"
    ).fetchall()
    write(
        "monthly.csv",
        "month tests failures rate lower95 upper95",
        [(m, n, k, round(k / n, 6), *wilson(k, n)) for m, n, k in months],
    )
    assert (sum(n for _, n, k in months), sum(k for _, n, k in months)) == (1567, 104)
    ref = fail[cal].mean()
    future = sum(day >= "2008-09-01" for day, *_ in days)
    rows = []
    for day, n, k, missing, roll in days:
        watch = day >= "2008-09-01"
        p = binom.sf(k - 1, n, ref)
        status = (
            ("Investigate" if p < 0.05 / future else "Monitor")
            if watch
            else "Reference"
        )
        rows.append(
            [
                day,
                n,
                k,
                round(k / n, 6),
                round(missing / 590 / n, 5),
                round(roll, 5),
                round(ref, 6),
                round(p, 8),
                status,
            ]
        )
    write(
        "daily.csv",
        "day tests failures failure_rate missing_fraction trailing_7_active_days reference_rate upper_tail_p status",
        rows,
    )
    print(
        "Months",
        months,
        "future test days",
        future,
        "alerts",
        [r[0] for r in rows if r[-1] == "Investigate"],
    )
    print(
        "Repeated timestamps",
        len(stamps) - len(set(stamps)),
        "missing cells",
        int(np.isnan(x).sum()),
    )
    db.close()


def contrast(values, failed):
    a, b = values[failed], values[~failed]
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    if min(len(a), len(b)) < 10 or np.ptp(np.r_[a, b]) == 0:
        return None
    u = mannwhitneyu(a, b, alternative="two-sided", method="asymptotic")
    return len(a), len(b), float(u.statistic / (len(a) * len(b))), float(u.pvalue)


def candidates(x, y, cal):
    # Eligibility and ranking use only rows dated before September.
    train = []
    for j, v in enumerate(x[cal].T):
        line = contrast(v, y[cal])
        if line and np.isfinite(v).mean() >= 0.8:
            train.append([j, *line])
    q = false_discovery_control([row[-1] for row in train], method="bh")
    ranked = sorted(
        [row + [float(a)] for row, a in zip(train, q)],
        key=lambda row: (row[-1], row[-2], row[0]),
    )
    write(
        "discovery.csv", "column_zero_based failed_n passed_n AUC p_value BH_q", ranked
    )
    # Challenge five pre-ranked hypotheses with a two-sided Bonferroni adjustment.
    selected = ranked[:5]
    output = []
    for j, a, b, auc, p, qval in selected:
        res = contrast(x[~cal, j], y[~cal])
        if not res:
            output.append([j, auc, qval, None, None, None, None, "Insufficient data"])
            continue
        m, n, other, p2 = res
        adj = min(1, p2 * len(selected))
        signal = (
            "Replicated"
            if qval <= 0.05 and adj <= 0.05 and (auc - 0.5) * (other - 0.5) > 0
            else "Unconfirmed"
        )
        output.append(
            [
                j,
                round(auc, 6),
                round(qval, 8),
                m,
                n,
                round(other, 6),
                round(adj, 8),
                signal,
            ]
        )
    write(
        "replication.csv",
        "column_zero_based discovery_auc discovery_q holdout_fail_n holdout_pass_n holdout_auc adjusted_p result",
        output,
    )
    print("Eligible signals", len(train), "discovery q<=.05", sum(q <= 0.05))
    print(*output, sep="\n")


def main():
    (BASE / "outputs").mkdir(exist_ok=True)
    x, stamps, y = source()
    cal = np.array([d < datetime(2008, 9, 1) for d in stamps])
    assert cal.sum() == 618 and y[cal].sum() == 65 and y[~cal].sum() == 39
    variation(x, stamps, y, cal)
    candidates(x, y, cal)


if __name__ == "__main__":
    main()
