SELECT a.*, p.FullName AS ActionOwner, f.Severity, f.AuditID, f.RecallID
FROM ([tblActions] AS a INNER JOIN [tblPeople] AS p ON a.OwnerID=p.PersonID)
INNER JOIN [tblFindings] AS f ON a.FindingID=f.FindingID;
