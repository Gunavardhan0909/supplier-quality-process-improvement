-- The review log is the authority for a completed effectiveness check.
-- Existing completed results are imported from reviewed, versioned demo records.
CREATE TABLE tblReviewEvents (
  EventID INTEGER PRIMARY KEY AUTOINCREMENT,
  ActionID TEXT NOT NULL REFERENCES tblActions(ActionID),
  ReviewerID TEXT NOT NULL REFERENCES tblPeople(PersonID),
  ReviewedOn TEXT NOT NULL CHECK(date(ReviewedOn,'+0 days') IS NOT NULL
                                 AND ReviewedOn=date(ReviewedOn,'+0 days')),
  Outcome TEXT NOT NULL CHECK(Outcome IN ('Pass','Fail')),
  Evidence TEXT NOT NULL CHECK(length(trim(Evidence))>0),
  FollowUpOn TEXT,
  CHECK((Outcome='Pass' AND FollowUpOn IS NULL) OR
        (Outcome='Fail' AND FollowUpOn IS NOT NULL AND date(FollowUpOn,'+0 days') IS NOT NULL
        AND FollowUpOn=date(FollowUpOn,'+0 days') AND FollowUpOn>=ReviewedOn))
);
CREATE INDEX review_order ON tblReviewEvents(ActionID, EventID DESC);

CREATE TRIGGER review_append_only BEFORE UPDATE ON tblReviewEvents
BEGIN SELECT RAISE(ABORT,'Append a new verification event'); END;
CREATE TRIGGER review_no_delete BEFORE DELETE ON tblReviewEvents
BEGIN SELECT RAISE(ABORT,'Review history must be retained'); END;

CREATE TRIGGER review_validate BEFORE INSERT ON tblReviewEvents
BEGIN
  SELECT CASE WHEN NOT EXISTS (
    SELECT 1 FROM tblActions a WHERE a.ActionID=NEW.ActionID
      AND a.CompletedOn IS NOT NULL AND a.CompletedOn<=NEW.ReviewedOn
      AND a.OwnerID<>NEW.ReviewerID AND length(trim(a.Evidence))>0)
    THEN RAISE(ABORT,'A completed action and independent reviewer are required') END;
  SELECT CASE WHEN EXISTS (
    SELECT 1 FROM tblReviewEvents e WHERE e.ActionID=NEW.ActionID AND e.ReviewedOn>NEW.ReviewedOn)
    THEN RAISE(ABORT,'Backdated verification') END;
END;

CREATE TRIGGER review_apply AFTER INSERT ON tblReviewEvents
BEGIN
  SELECT CASE WHEN NEW.EventID<>(SELECT max(EventID) FROM tblReviewEvents)
    THEN RAISE(ABORT,'Review IDs must increase') END;
  UPDATE tblActions SET Stage=CASE NEW.Outcome WHEN 'Pass' THEN 'Verified' ELSE 'Reopened' END,
    ReviewerID=NEW.ReviewerID, VerifiedOn=NEW.ReviewedOn, Effectiveness=NEW.Evidence
    WHERE ActionID=NEW.ActionID;
END;

CREATE TRIGGER action_no_shortcut BEFORE INSERT ON tblActions
WHEN NEW.Stage IN ('Reopened','Verified')
BEGIN SELECT RAISE(ABORT,'Post a review event after recording the action'); END;
CREATE TRIGGER action_consistency BEFORE UPDATE ON tblActions
WHEN NEW.Stage IN ('Reopened','Verified') OR OLD.Stage IN ('Reopened','Verified')
BEGIN
  SELECT CASE WHEN NOT EXISTS (
    SELECT 1 FROM tblReviewEvents e WHERE e.ActionID=NEW.ActionID
    AND e.EventID=(SELECT max(EventID) FROM tblReviewEvents WHERE ActionID=NEW.ActionID)
    AND NEW.Stage=CASE e.Outcome WHEN 'Pass' THEN 'Verified' ELSE 'Reopened' END
    AND NEW.Effectiveness=e.Evidence AND NEW.ReviewerID=e.ReviewerID AND NEW.VerifiedOn=e.ReviewedOn
    AND NEW.FindingID=OLD.FindingID AND NEW.ActionID=OLD.ActionID AND NEW.OwnerID=OLD.OwnerID
    AND NEW.Kind=OLD.Kind AND NEW.Task=OLD.Task AND NEW.Evidence=OLD.Evidence
    AND NEW.CompletedOn=OLD.CompletedOn)
  THEN RAISE(ABORT,'Outcome or evidence disagrees with latest independent review') END;
END;
CREATE VIEW qReopened AS
SELECT a.ActionID,a.FindingID,a.OwnerID,e.ReviewerID,e.ReviewedOn,e.Evidence,e.FollowUpOn
FROM tblActions a JOIN tblReviewEvents e ON a.ActionID=e.ActionID
WHERE e.EventID=(SELECT MAX(x.EventID) FROM tblReviewEvents x WHERE x.ActionID=a.ActionID)
AND e.Outcome='Fail';
