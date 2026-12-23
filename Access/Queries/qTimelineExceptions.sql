SELECT f.FindingID AS RecordID, 'Audit or notice chronology' AS IssueText
FROM (tblFindings AS f INNER JOIN tblAudits AS a ON f.AuditID=a.AuditID) INNER JOIN tblNotices AS n ON f.RecallID=n.RecallID
WHERE f.FoundOn<a.AuditDate OR f.FoundOn<n.IssueDate OR a.Stage='Planned'
UNION ALL SELECT x.ActionID, 'Action predates finding' FROM tblActions AS x INNER JOIN tblFindings AS f ON x.FindingID=f.FindingID WHERE x.AssignedOn<f.FoundOn
UNION ALL SELECT i.InvestigationID, 'Investigation predates finding' FROM tblInvestigations AS i INNER JOIN tblFindings AS f ON i.FindingID=f.FindingID WHERE i.InvestigatedOn<f.FoundOn
UNION ALL SELECT b.RecallID, 'Invalid expansion chronology' FROM tblNotices AS b INNER JOIN tblNotices AS p ON b.RelatedID=p.RecallID WHERE b.IssueDate<=p.IssueDate;
