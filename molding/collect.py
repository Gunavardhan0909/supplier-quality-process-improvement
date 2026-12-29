"""Make the compact extract from a lower-workpiece CSV or the full Zenodo ZIP."""

from pathlib import Path
from zipfile import ZipFile
import csv, gzip, hashlib, io, sys

BASE = Path(__file__).resolve().parent
MEMBER = "injection_molding/lower_workpiece/static_data.csv"
SOURCE_SHA = "613f82a2a5f1b185003b2825ba2a99d6be787051660cf4fe194c0ddb7829d1a6"


def project(raw):
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError(
            "The source changed. Review the new version before ingesting it."
        )
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";")
    target = io.StringIO()
    w = csv.writer(target, lineterminator="\n")
    w.writerow(["cycle", "condition", "day", "weight", "trace_missing", "Q304"])
    for r in rows:
        w.writerow(
            [
                r["lower_workpiece_id"],
                r["class_value"],
                r["date"],
                r["weight"].replace(",", "."),
                int(r["file_name"] == "Missing"),
                r["Q304"],
            ]
        )
    return target.getvalue().encode()


def main(path):
    if path.suffix == ".zip":
        with ZipFile(path) as z:
            raw = z.read(MEMBER)
    else:
        raw = path.read_bytes()
    body = project(raw)
    dest = BASE / "data/cycles.csv.gz"
    if dest.exists() and gzip.decompress(dest.read_bytes()) != body:
        raise ValueError("Extract changed. Reconcile the two versions first.")
    if not dest.exists():
        dest.write_bytes(gzip.compress(body, mtime=0))
    print(hashlib.sha256(body).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
