SELECT a.AuditID, a.Title, a.AuditDate, a.Stage, Count(f.FindingID) AS FindingCount,
Sum(IIf(f.FindingState='Open',1,0)) AS OpenFindings
FROM tblAudits AS a LEFT JOIN qFindingStatus AS f ON a.AuditID=f.AuditID
GROUP BY a.AuditID,a.Title,a.AuditDate,a.Stage ORDER BY a.AuditDate;
