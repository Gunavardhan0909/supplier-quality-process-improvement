"""Run a failed check and a subsequent retest in a disposable copy of the sample."""

from pathlib import Path
import sqlite3


def demo():
    uri = Path(__file__).with_name("Supplier_Quality.sqlite").resolve().as_uri()
    source = sqlite3.connect(uri + "?mode=ro", uri=True)
    db = sqlite3.connect(":memory:")
    try:
        source.backup(db)
        db.execute("PRAGMA foreign_keys=ON")

        def report():
            print(
                db.execute("""SELECT f.FindingID, f.FindingState, a.Stage, r.FollowUpOn
              FROM tblActions a JOIN qFindingStatus f USING(FindingID)
              LEFT JOIN qReopened r ON r.ActionID=a.ActionID WHERE a.ActionID='CA01'""").fetchone()
            )

        report()
        for event in [
            (
                "2026-11-05",
                "Fail",
                "Repeat code missed in new challenge file",
                "2026-11-10",
            ),
            (
                "2026-11-09",
                "Pass",
                "After index correction, all codes matched in the retest",
                None,
            ),
        ]:
            db.execute(
                """INSERT INTO tblReviewEvents
            (ActionID, ReviewerID, ReviewedOn, Outcome, Evidence, FollowUpOn)
            VALUES ('CA01','P01',?,?,?,?)""",
                event,
            )
            report()
        for row in db.execute("""SELECT ReviewedOn,Outcome,Evidence FROM tblReviewEvents
           WHERE ActionID='CA01' ORDER BY EventID"""):
            print(*row)
    finally:
        source.close()
        db.close()


if __name__ == "__main__":
    demo()
