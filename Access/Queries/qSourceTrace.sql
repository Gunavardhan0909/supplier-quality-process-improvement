SELECT f.FindingID,f.FindingState,a.Title,n.RecallID,n.Brand,n.Models,n.RelatedID,n.SourceURL
FROM (qFindingStatus AS f INNER JOIN tblAudits AS a ON a.AuditID=f.AuditID)
INNER JOIN tblNotices AS n ON f.RecallID=n.RecallID;
