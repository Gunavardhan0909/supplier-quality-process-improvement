SELECT q.ActionID,q.FindingID,q.ActionOwner,p.FullName AS ReviewerName,q.TargetDate,q.DaysLate,q.Evidence
FROM qActionRegister AS q INNER JOIN tblPeople AS p ON q.ReviewerID=p.PersonID
WHERE q.Stage='Awaiting review' ORDER BY q.TargetDate;
